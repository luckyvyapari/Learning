# Research Papers for AI Engineer Interviews

Ten papers that interviewers commonly expect you to know.

- [Summaries in simple English](./summaries-english.md)
- [Summaries in Hinglish](./summaries-hinglish.md)

## Which paper is which

| # | Topic | PDF in `pdfs/` | Title | Authors | Year | Official link |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Transformers | `01-attention-is-all-you-need.pdf` | Attention Is All You Need | Vaswani, Shazeer, Parmar, Uszkoreit, Jones, Gomez, Kaiser, Polosukhin | 2017 | [arXiv 1706.03762](https://arxiv.org/abs/1706.03762) |
| 2 | LoRA | `02-lora.pdf` | LoRA: Low-Rank Adaptation of Large Language Models | Hu, Shen, Wallis, Allen-Zhu, Li, Wang, Wang, Chen | 2021 | [arXiv 2106.09685](https://arxiv.org/abs/2106.09685) |
| 3 | PEFT | `03-peft-survey.pdf` | Scaling Down to Scale Up: A Guide to Parameter-Efficient Fine-Tuning | Lialin, Deshpande, Yao, Rumshisky | 2023 (v2 2024) | [arXiv 2303.15647](https://arxiv.org/abs/2303.15647) |
| 4 | ViT | `04-vision-transformer.pdf` | An Image Is Worth 16x16 Words: Transformers for Image Recognition at Scale | Dosovitskiy, Beyer, Kolesnikov, Weissenborn, Zhai, Unterthiner, Dehghani, Minderer, Heigold, Gelly, Uszkoreit, Houlsby | 2020 | [arXiv 2010.11929](https://arxiv.org/abs/2010.11929) |
| 5 | VAE | `05-vae.pdf` | Auto-Encoding Variational Bayes | Kingma, Welling | 2013 | [arXiv 1312.6114](https://arxiv.org/abs/1312.6114) |
| 6 | GANs | `06-gan.pdf` | Generative Adversarial Nets | Goodfellow, Pouget-Abadie, Mirza, Xu, Warde-Farley, Ozair, Courville, Bengio | 2014 | [arXiv 1406.2661](https://arxiv.org/abs/1406.2661) |
| 7 | BERT | `07-bert.pdf` | BERT: Pre-training of Deep Bidirectional Transformers for Language Understanding | Devlin, Chang, Lee, Toutanova | 2018 | [arXiv 1810.04805](https://arxiv.org/abs/1810.04805) |
| 8 | Diffusion (Stable Diffusion) | `08-latent-diffusion.pdf` | High-Resolution Image Synthesis with Latent Diffusion Models | Rombach, Blattmann, Lorenz, Esser, Ommer | 2021 | [arXiv 2112.10752](https://arxiv.org/abs/2112.10752) |
| 9 | RAG | `09-rag.pdf` | Retrieval-Augmented Generation for Knowledge-Intensive NLP Tasks | Lewis, Perez, Piktus, Petroni, Karpukhin, Goyal, Küttler, Lewis, Yih, Rocktäschel, Riedel, Kiela | 2020 | [arXiv 2005.11401](https://arxiv.org/abs/2005.11401) |
| 10 | GPT | `10-gpt-1.pdf` | Improving Language Understanding by Generative Pre-Training | Radford, Narasimhan, Salimans, Sutskever | 2018 | [OpenAI](https://cdn.openai.com/research-covers/language-unsupervised/language_understanding_paper.pdf) |

## Notes on the choices

- **PEFT** is a family of methods, not one paper. The survey above covers the family, including LoRA and adapters. The early adapter paper is [Houlsby et al., 2019](https://arxiv.org/abs/1902.00751).
- **Stable Diffusion** is built on the Latent Diffusion paper. The base diffusion method is [DDPM, Ho et al., 2020](https://arxiv.org/abs/2006.11239).
- **GPT** here is GPT-1, the first paper of the series. It is not on arXiv. Later papers: [GPT-3](https://arxiv.org/abs/2005.14165).

## Getting the PDFs

Only the PEFT survey is kept in git, because it is licensed [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) (copy is unchanged; authors as listed above). The other arXiv papers use arXiv's non-exclusive licence, which does not give others the right to redistribute them, and the GPT-1 PDF has no open licence that we found. Download them from the official sources:

```bash
./download.sh
```

## Suggested reading order

Transformers, BERT, GPT, LoRA, PEFT, RAG, ViT, VAE, GAN, Diffusion.
