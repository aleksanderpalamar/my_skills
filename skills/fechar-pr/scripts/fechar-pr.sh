#!/usr/bin/env bash
set -euo pipefail

fail() {
  echo "PAROU: $*" >&2
  exit 1
}

usage() {
  echo "uso: fechar-pr.sh <PR> [--conferir] [--metodo merge|squash|rebase]" >&2
  exit 2
}

parse() {
  number="" method=merge check_only=false
  while [[ $# -gt 0 ]]; do
    case "$1" in
      --conferir) check_only=true ;;
      --metodo) method="${2:-}"; shift ;;
      *) number="$1" ;;
    esac
    shift
  done
  [[ "$number" =~ ^[0-9]+$ ]] || usage
  [[ "$method" =~ ^(merge|squash|rebase)$ ]] || usage
}

field() {
  gh pr view "$number" --json "$1" -q ".$1"
}

load() {
  main_tree="$(git worktree list --porcelain | sed -n '1s/^worktree //p')"
  cd "$main_tree"
  state="$(field state)"
  branch="$(field headRefName)"
  base="$(field baseRefName)"
  head="$(field headRefOid)"
  fork="$(field isCrossRepository)"
  [[ "$branch" != "$base" || "$fork" == true ]] || fail "a branch do PR é a própria base"
  tree="$(git worktree list --porcelain | awk -v ref="branch refs/heads/$branch" \
    '/^worktree /{path=substr($0,10)} $0==ref{print path}')"
  if [[ "$fork" == true ]]; then
    tree=""
  fi
}

has_local_branch() {
  [[ "$fork" != true ]] && git show-ref --verify --quiet "refs/heads/$branch"
}

check_local() {
  local untracked=all
  has_local_branch || return 0
  [[ "$(git rev-parse "refs/heads/$branch")" == "$head" ]] \
    || fail "a branch local $branch não está igual ao PR; há commit sem push ou falta atualizar"
  [[ -n "$tree" ]] || return 0
  if [[ "$tree" == "$main_tree" ]]; then
    untracked=no
  fi
  [[ -z "$(git -C "$tree" status --porcelain --untracked-files="$untracked")" ]] \
    || fail "há mudanças sem commit em $tree"
}

check_ci() {
  local output pending
  if ! output="$(gh pr checks "$number" --json name,bucket \
    -q '.[] | select(.bucket != "pass" and .bucket != "skipping") | "\(.name): \(.bucket)"' 2>&1)"; then
    [[ "$output" == *"no checks reported"* ]] || fail "não consegui ler o CI: $output"
    echo "Aviso: o PR não tem verificações de CI."
    return 0
  fi
  pending="$output"
  [[ -z "$pending" ]] || fail "CI sem aprovação completa:"$'\n'"$pending"
}

check_threads() {
  local slug open
  slug="$(gh repo view --json nameWithOwner -q .nameWithOwner)"
  open="$(gh api graphql --paginate \
    -f owner="${slug%/*}" -f name="${slug#*/}" -F number="$number" \
    -f query='query($owner:String!,$name:String!,$number:Int!,$endCursor:String){
      repository(owner:$owner,name:$name){pullRequest(number:$number){
        reviewThreads(first:100,after:$endCursor){
          pageInfo{hasNextPage endCursor} nodes{isResolved path}}}}}' \
    -q '.data.repository.pullRequest.reviewThreads.nodes[] | select(.isResolved | not) | .path')"
  [[ -z "$open" ]] || fail "conversas abertas em:"$'\n'"$open"
}

check_open() {
  local status
  [[ "$state" == OPEN ]] || fail "o PR #$number está $state"
  [[ "$(field isDraft)" == false ]] || fail "o PR #$number é rascunho"
  check_ci
  check_threads
  status="$(field mergeStateStatus)"
  case "$status" in
    DIRTY) fail "o PR tem conflito com $base" ;;
    BEHIND) fail "a branch está atrás de $base" ;;
    BLOCKED) fail "o GitHub bloqueia o merge: falta revisão, label ou verificação obrigatória" ;;
  esac
}

confirm_merged() {
  local attempt
  for attempt in 1 2 3 4 5; do
    state="$(field state)"
    [[ "$state" != MERGED ]] || return 0
    sleep "${ESPERA:-3}"
  done
  fail "o GitHub não confirmou o merge (estado $state); nenhuma branch foi apagada"
}

update_base() {
  local current
  if [[ "$tree" == "$main_tree" ]]; then
    git switch "$base"
  fi
  current="$(git branch --show-current)"
  if [[ "$current" == "$base" ]]; then
    git pull --ff-only origin "$base"
    return
  fi
  git fetch origin "$base:$base"
}

remove_local() {
  has_local_branch || return 0
  if [[ -n "$tree" && "$tree" != "$main_tree" ]]; then
    git worktree remove "$tree"
    echo "Worktree removida: $tree"
  fi
  git branch -D "$branch"
}

remove_remote() {
  local dependents remote
  [[ "$fork" != true ]] || return 0
  dependents="$(gh pr list --base "$branch" --state open --json number -q '.[].number')"
  if [[ -n "$dependents" ]]; then
    echo "Branch remota $branch mantida: é base dos PRs abertos" $dependents
    return
  fi
  remote="$(git ls-remote --heads origin "refs/heads/$branch")"
  [[ -n "$remote" ]] || return 0
  [[ "${remote%%[[:space:]]*}" == "$head" ]] \
    || fail "a branch remota $branch recebeu commits depois do merge; não apaguei"
  git push origin --delete "$branch"
}

report() {
  echo "PR #$number mesclado; $base em $(git rev-parse --short "$base")"
  gh pr view "$number" --json closingIssuesReferences \
    -q '.closingIssuesReferences[].number' | while read -r issue; do
    echo "Issue #$issue: $(gh issue view "$issue" --json state -q .state)"
  done
}

main() {
  parse "$@"
  load
  check_local
  if [[ "$state" != MERGED ]]; then
    check_open
  fi
  if [[ "$check_only" == true ]]; then
    echo "PR #$number pronto ($state): $branch -> $base em ${head:0:7}"
    return
  fi
  if [[ "$state" != MERGED ]]; then
    gh pr merge "$number" "--$method" --match-head-commit "$head"
    confirm_merged
  fi
  update_base
  remove_local
  remove_remote
  report
}

main "$@"
