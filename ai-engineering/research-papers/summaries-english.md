# Paper Summaries (Simple English)

Which PDF is which: see [README](./README.md). Hinglish version: [summaries-hinglish.md](./summaries-hinglish.md).

## 1. Attention Is All You Need (2017)

**Problem.** Translation models used RNNs. An RNN reads one word at a time, so training is slow and far-away words are hard to connect.

**Idea.** Remove recurrence and convolution. Use only attention. This design is the **Transformer**.

**How it works.**
- **Self-attention:** every token looks at every other token and decides how much each one matters. `Attention(Q,K,V) = softmax(QKᵀ / √d_k) V`.
- Dividing by `√d_k` stops large dot products from making the softmax gradients very small.
- **Multi-head attention:** 8 attention heads run in parallel and learn different relations.
- **Positional encoding** (sine and cosine) adds word order.
- Encoder and decoder have 6 layers each. The decoder mask hides future tokens.

**Result.** 28.4 BLEU English to German and 41.8 BLEU English to French on WMT 2014, with much less training cost.

**Remember for interviews.** Q, K, V; why scale by `√d_k`; why multi-head; why position is needed; attention cost grows with the square of sequence length.

## 2. LoRA (2021)

**Problem.** Full fine-tuning of a large model updates all weights. It needs a lot of GPU memory, and each task needs a full copy of the model.

**Idea.** Freeze the original weights `W`. Learn only a small update made of two thin matrices: `W' = W + BA`, with rank `r` much smaller than the size of `W`.

**How it works.**
- `A` starts with random values and `B` starts at zero, so training starts from the original model.
- After training, `BA` can be merged into `W`. So there is no extra inference latency.
- You can keep one base model and swap small adapters for different tasks.

**Result.** For GPT-3 175B: up to 10,000 times fewer trainable parameters and 3 times less GPU memory, with quality equal to or better than fine-tuning.

**Remember for interviews.** Meaning of rank `r` and `alpha` (the update is scaled by `alpha / r`); why merging works; LoRA vs full fine-tuning vs QLoRA (LoRA on a quantized base model, a later paper).

## 3. PEFT Survey: Scaling Down to Scale Up (2023)

**Problem.** Large models are expensive to fine-tune. Many methods train only a few parameters, and it is hard to compare them.

**Idea.** Group the methods into a clear taxonomy and test them in the same way.

**Main groups.**
- **Additive:** add new parameters. Examples: adapters (small layers inside the model), soft prompts and prefix tuning, IA3.
- **Selective:** train only some existing parameters. Example: BitFit trains only bias terms.
- **Reparametrization:** write the update in a low-rank form. Example: LoRA.
- **Hybrid:** mix of the above.

**Result.** The authors tested 15 methods on models up to 11B parameters. Methods reported to beat LoRA had difficulty doing so when tuning budget and number of epochs were small.

**Remember for interviews.** PEFT is the family; LoRA is one member. Choose by memory limit, inference latency, and number of tasks. LoRA is a strong default.

## 4. Vision Transformer, ViT (2020)

**Problem.** Computer vision mostly used CNNs.

**Idea.** Use a standard Transformer encoder on images. Treat small image patches like words.

**How it works.**
- Cut the image into fixed patches, for example 16x16 pixels.
- Flatten each patch and project it with a linear layer. This gives patch embeddings.
- Add position embeddings and a `[class]` token. Run the Transformer encoder. Classify from the class token.

**Result.** With small training data, ViT is worse than similar CNNs. With large pre-training data (14M to 300M images), it matches or beats them. It reached 88.55% on ImageNet after JFT-300M pre-training.

**Remember for interviews.** CNNs have built-in inductive bias (locality, translation equivariance). ViT has little, so it needs more data.

## 5. VAE: Auto-Encoding Variational Bayes (2013)

**Problem.** We want to learn hidden (latent) variables that explain data, but the true posterior cannot be computed.

**Idea.** Train an **encoder** that approximates the posterior and a **decoder** that rebuilds the data, at the same time.

**How it works.**
- The encoder gives a mean and a variance, not one fixed code.
- **Reparameterization trick:** `z = μ + σ·ε`, with `ε` from a standard normal. Now gradients can pass through the sampling step.
- The model maximizes the **ELBO**: reconstruction quality minus the KL divergence between the encoder distribution and the prior.

**Result.** Efficient training with normal gradient methods on large datasets.

**Remember for interviews.** VAE vs plain autoencoder; the two loss terms; why the trick is needed; VAE images are often blurry.

## 6. GAN: Generative Adversarial Nets (2014)

**Problem.** Generative models needed hard probability calculations.

**Idea.** Two networks play a game. The **generator** makes fake samples from noise. The **discriminator** says if a sample is real or fake.

**How it works.**
- Minimax objective: `min_G max_D E[log D(x)] + E[log(1 − D(G(z)))]`.
- In practice the generator maximizes `log D(G(z))`, which gives stronger gradients early in training.
- In theory, the best point is when the generator matches the data distribution and `D` outputs 1/2 everywhere.
- Only backpropagation is needed. No Markov chains.

**Result.** Showed the method works on MNIST, Toronto Face Database and CIFAR-10.

**Remember for interviews.** Mode collapse, unstable training, GAN vs VAE vs diffusion.

## 7. BERT (2018)

**Problem.** Earlier language models read text mainly in one direction, and labeled data is limited.

**Idea.** Pre-train a Transformer **encoder** that reads left and right context together, then fine-tune it for each task.

**How it works.**
- **Masked language modeling:** pick 15% of tokens and predict them. Of these, 80% become `[MASK]`, 10% become a random word, 10% stay the same.
- **Next sentence prediction:** decide if sentence B really follows sentence A.
- `[CLS]` is used for classification and `[SEP]` separates sentences.
- Sizes: BERT-base (12 layers, 110M parameters) and BERT-large (24 layers, 340M).

**Result.** Best results on 11 NLP tasks at that time, for example 80.5% on GLUE.

**Remember for interviews.** BERT vs GPT: encoder vs decoder, bidirectional vs left-to-right, understanding vs generation. BERT-style encoders are the base of many embedding models.

## 8. Latent Diffusion Models, the base of Stable Diffusion (2021)

**Problem.** Diffusion models make very good images, but working on raw pixels is very slow and costly.

**Idea.** Run diffusion in a smaller **latent space** made by a pre-trained autoencoder.

**How it works.**
- An encoder compresses the image into a latent. A decoder turns a latent back into an image.
- Training: add noise to the latent step by step, and train a **U-Net** to predict the noise.
- Generation: start from pure noise, remove noise over many steps, then decode.
- **Cross-attention** lets text or bounding boxes control the output.

**Result.** Much lower compute than pixel diffusion, with strong results in inpainting, super-resolution, and text-to-image.

**Remember for interviews.** Forward and reverse process; why latent space; role of the autoencoder, U-Net, and text encoder; classifier-free guidance.

## 9. RAG (2020)

**Problem.** A language model stores knowledge in its weights. That knowledge can be old or wrong, is hard to update, and has no source.

**Idea.** Combine a generator with a **retriever** that fetches documents at answer time.

**How it works.**
- Retriever: **DPR**, which encodes question and documents into vectors.
- Index: Wikipedia split into 100-word chunks.
- Generator: **BART**, which reads the question plus retrieved text.
- **RAG-Sequence** uses the same document for the whole answer. **RAG-Token** can use a different document for each token.
- Question encoder and generator are trained together.

**Result.** State of the art on three open-domain QA tasks, and more factual and specific text than BART alone.

**Remember for interviews.** The paper trains the parts together. Most production "RAG" today only retrieves and puts text into the prompt. Know chunking, embeddings, reranking, and when to use RAG instead of fine-tuning.

## 10. GPT-1: Generative Pre-Training (2018)

**Problem.** Labeled data is small, but unlabeled text is huge.

**Idea.** First pre-train a model to predict the next word. Then fine-tune it on each task.

**How it works.**
- A Transformer **decoder** with 12 layers and masked self-attention.
- Pre-training data: BooksCorpus.
- Fine-tuning keeps the language-model loss as an extra objective.
- Tasks are turned into one token sequence, so the model needs few changes.

**Result.** Beat the best results on 9 of 12 tasks.

**Remember for interviews.** Pre-train then fine-tune; autoregressive decoding. GPT-2 and GPT-3 scaled this up, and GPT-3 showed few-shot learning from the prompt.
