#!/usr/bin/env bash
# Download the ten papers from their official sources into ./pdfs
set -euo pipefail
dir="$(cd "$(dirname "$0")" && pwd)/pdfs"
mkdir -p "$dir"

get() {
  [ -f "$dir/$1" ] && return 0
  curl -sSfL -o "$dir/$1.part" "$2"
  mv "$dir/$1.part" "$dir/$1"
  echo "downloaded $1"
  sleep 3
}

get 01-attention-is-all-you-need.pdf https://arxiv.org/pdf/1706.03762
get 02-lora.pdf https://arxiv.org/pdf/2106.09685
get 03-peft-survey.pdf https://arxiv.org/pdf/2303.15647
get 04-vision-transformer.pdf https://arxiv.org/pdf/2010.11929
get 05-vae.pdf https://arxiv.org/pdf/1312.6114
get 06-gan.pdf https://arxiv.org/pdf/1406.2661
get 07-bert.pdf https://arxiv.org/pdf/1810.04805
get 08-latent-diffusion.pdf https://arxiv.org/pdf/2112.10752
get 09-rag.pdf https://arxiv.org/pdf/2005.11401
get 10-gpt-1.pdf https://cdn.openai.com/research-covers/language-unsupervised/language_understanding_paper.pdf
