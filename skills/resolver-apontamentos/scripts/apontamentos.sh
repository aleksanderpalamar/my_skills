#!/usr/bin/env bash
set -euo pipefail

usage() {
  echo "uso: apontamentos.sh listar <PR> | responder <thread-id> < resposta.md" >&2
  exit 2
}

list_threads() {
  local number="$1" slug
  slug="$(gh repo view --json nameWithOwner -q .nameWithOwner)"
  gh api graphql --paginate \
    -f owner="${slug%/*}" -f name="${slug#*/}" -F number="$number" \
    -f query='query($owner:String!,$name:String!,$number:Int!,$endCursor:String){
      repository(owner:$owner,name:$name){pullRequest(number:$number){
        reviewThreads(first:50,after:$endCursor){
          pageInfo{hasNextPage endCursor}
          nodes{id isResolved isOutdated path line
            comments(first:50){nodes{author{login} body url}}}}}}}' \
    -q '.data.repository.pullRequest.reviewThreads.nodes[]
      | select(.isResolved | not)
      | "=== \(.id)\n\(.path):\(.line // "sem linha")\(if .isOutdated then " (desatualizado)" else "" end)\n"
        + ([.comments.nodes[] | "[\(.author.login // "desconhecido")] \(.url)\n\(.body)"] | join("\n---\n"))'
}

list_reviews() {
  gh pr view "$1" --json reviews \
    -q '.reviews[] | select(.body != "") | "=== revisão de \(.author.login) (\(.state))\n\(.body | split("<details>")[0])"'
}

list() {
  local threads
  threads="$(list_threads "$1")"
  echo "${threads:-Nenhuma conversa aberta no PR #$1.}"
  list_reviews "$1"
}

reply() {
  local body
  [[ -t 0 ]] && usage
  body="$(cat)"
  [[ -n "${body//[[:space:]]/}" ]] || { echo "resposta vazia" >&2; return 1; }
  gh api graphql -f thread="$1" -f body="$body" \
    -f query='mutation($thread:ID!,$body:String!){
      addPullRequestReviewThreadReply(input:{pullRequestReviewThreadId:$thread,body:$body}){comment{url}}}' \
    -q '.data.addPullRequestReviewThreadReply.comment.url'
  gh api graphql -f thread="$1" \
    -f query='mutation($thread:ID!){resolveReviewThread(input:{threadId:$thread}){thread{isResolved}}}' \
    -q '"resolvida: \(.data.resolveReviewThread.thread.isResolved)"'
}

[[ $# -eq 2 ]] || usage
case "$1" in
  listar) list "$2" ;;
  responder) reply "$2" ;;
  *) usage ;;
esac
