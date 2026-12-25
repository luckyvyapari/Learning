# Paper Summaries (Hinglish)

Kaunsi PDF kaunsa paper hai: [README](./README.md) dekho. Simple English version: [summaries-english.md](./summaries-english.md).

## 1. Attention Is All You Need (2017)

**Problem.** Translation models RNN use karte the. RNN ek time pe ek word padhta hai, isliye training slow thi aur door wale words ko connect karna mushkil tha.

**Idea.** Recurrence aur convolution hata do, sirf attention rakho. Isi design ka naam **Transformer** hai.

**Kaise kaam karta hai.**
- **Self-attention:** har token baaki sab tokens ko dekhta hai aur decide karta hai kaunsa kitna important hai. `Attention(Q,K,V) = softmax(QKᵀ / √d_k) V`.
- `√d_k` se divide isliye, warna bade dot products ki wajah se softmax ke gradients bahut chhote ho jaate hain.
- **Multi-head attention:** 8 heads parallel chalte hain aur alag-alag relations seekhte hain.
- **Positional encoding** (sine aur cosine) se word order ki information milti hai.
- Encoder aur decoder mein 6-6 layers. Decoder ka mask future tokens chhupa deta hai.

**Result.** WMT 2014 pe English se German 28.4 BLEU aur English se French 41.8 BLEU, woh bhi kaafi kam training cost mein.

**Interview ke liye yaad rakho.** Q, K, V kya hain; `√d_k` kyun; multi-head kyun; position kyun chahiye; attention ka cost sequence length ke square se badhta hai.

## 2. LoRA (2021)

**Problem.** Full fine-tuning mein saare weights update hote hain. GPU memory bahut lagti hai aur har task ke liye model ki poori copy chahiye.

**Idea.** Original weights `W` freeze karo. Sirf ek chhota update seekho jo do patli matrices se banta hai: `W' = W + BA`, jahan rank `r` bahut chhota hota hai.

**Kaise kaam karta hai.**
- `A` random se start hoti hai aur `B` zero se, isliye training original model se hi shuru hoti hai.
- Training ke baad `BA` ko `W` mein merge kar sakte ho. Matlab inference mein extra latency nahi.
- Ek base model rakho aur har task ke liye chhota adapter swap karo.

**Result.** GPT-3 175B pe 10,000 times tak kam trainable parameters aur 3 times kam GPU memory, quality fine-tuning ke barabar ya better.

**Interview ke liye yaad rakho.** Rank `r` aur `alpha` ka matlab (update `alpha / r` se scale hota hai); merge kyun possible hai; LoRA vs full fine-tuning vs QLoRA (quantized base model pe LoRA, yeh baad ka paper hai).

## 3. PEFT Survey: Scaling Down to Scale Up (2023)

**Problem.** Bade models ko fine-tune karna mehenga hai. Kam parameters train karne ke bahut methods hain aur unko compare karna mushkil hai.

**Idea.** Methods ko ek clear taxonomy mein group karo aur sabko same tareeke se test karo.

**Main groups.**
- **Additive:** naye parameters add karo. Examples: adapters (model ke andar chhoti layers), soft prompts aur prefix tuning, IA3.
- **Selective:** existing parameters mein se sirf kuch train karo. Example: BitFit sirf bias terms train karta hai.
- **Reparametrization:** update ko low-rank form mein likho. Example: LoRA.
- **Hybrid:** upar walon ka mix.

**Result.** Authors ne 11B parameters tak ke models pe 15 methods test kiye. Jin methods ko LoRA se better bataya gaya tha, woh kam tuning budget aur kam epochs mein LoRA ko aasani se beat nahi kar paaye.

**Interview ke liye yaad rakho.** PEFT poori family ka naam hai, LoRA uska ek member. Choose karo memory limit, inference latency aur tasks ki sankhya dekh ke. LoRA ek strong default hai.

## 4. Vision Transformer, ViT (2020)

**Problem.** Computer vision mein mostly CNN use hote the.

**Idea.** Images pe normal Transformer encoder lagao. Image ke chhote patches ko words ki tarah treat karo.

**Kaise kaam karta hai.**
- Image ko fixed patches mein kaato, jaise 16x16 pixels.
- Har patch ko flatten karke linear layer se project karo. Yeh patch embeddings hain.
- Position embeddings aur ek `[class]` token add karo, encoder chalao, class token se classify karo.

**Result.** Kam data pe ViT similar CNNs se kamzor hai. Bade pre-training data (14M se 300M images) pe unke barabar ya aage. JFT-300M pre-training ke baad ImageNet pe 88.55%.

**Interview ke liye yaad rakho.** CNN mein built-in inductive bias hota hai (locality, translation equivariance). ViT mein bahut kam hai, isliye usko zyada data chahiye.

## 5. VAE: Auto-Encoding Variational Bayes (2013)

**Problem.** Humein data ko explain karne wale hidden (latent) variables seekhne hain, lekin true posterior calculate nahi ho sakta.

**Idea.** Ek **encoder** jo posterior ko approximate kare aur ek **decoder** jo data wapas banaye, dono ko saath train karo.

**Kaise kaam karta hai.**
- Encoder ek fixed code nahi, balki mean aur variance deta hai.
- **Reparameterization trick:** `z = μ + σ·ε`, jahan `ε` standard normal se aata hai. Ab sampling step ke through gradient ja sakta hai.
- Model **ELBO** maximize karta hai: reconstruction quality minus KL divergence (encoder distribution aur prior ke beech).

**Result.** Normal gradient methods se bade datasets pe efficient training.

**Interview ke liye yaad rakho.** VAE vs simple autoencoder; loss ke do terms; trick kyun chahiye; VAE ki images aksar blurry hoti hain.

## 6. GAN: Generative Adversarial Nets (2014)

**Problem.** Generative models mein mushkil probability calculations karni padti thi.

**Idea.** Do networks ek game khelte hain. **Generator** noise se fake samples banata hai. **Discriminator** batata hai sample real hai ya fake.

**Kaise kaam karta hai.**
- Minimax objective: `min_G max_D E[log D(x)] + E[log(1 − D(G(z)))]`.
- Practice mein generator `log D(G(z))` maximize karta hai, kyunki isse shuru mein strong gradients milte hain.
- Theory mein best point woh hai jahan generator data distribution match kare aur `D` har jagah 1/2 output de.
- Sirf backpropagation chahiye, Markov chains nahi.

**Result.** MNIST, Toronto Face Database aur CIFAR-10 pe method kaam karta dikhaya.

**Interview ke liye yaad rakho.** Mode collapse, unstable training, GAN vs VAE vs diffusion.

## 7. BERT (2018)

**Problem.** Pehle ke language models mostly ek direction mein padhte the, aur labeled data kam hota hai.

**Idea.** Transformer **encoder** ko pre-train karo jo left aur right dono context saath padhe, phir har task ke liye fine-tune karo.

**Kaise kaam karta hai.**
- **Masked language modeling:** 15% tokens chuno aur unko predict karo. Unmein se 80% `[MASK]` bante hain, 10% random word, 10% same rehte hain.
- **Next sentence prediction:** batao ki sentence B sach mein sentence A ke baad aata hai ya nahi.
- `[CLS]` classification ke liye aur `[SEP]` sentences alag karne ke liye.
- Sizes: BERT-base (12 layers, 110M parameters) aur BERT-large (24 layers, 340M).

**Result.** Us time 11 NLP tasks pe best results, jaise GLUE pe 80.5%.

**Interview ke liye yaad rakho.** BERT vs GPT: encoder vs decoder, bidirectional vs left-to-right, understanding vs generation. Bahut saare embedding models BERT-style encoder pe bane hain.

## 8. Latent Diffusion Models, Stable Diffusion ka base (2021)

**Problem.** Diffusion models bahut achhi images banate hain, lekin raw pixels pe kaam karna bahut slow aur mehenga hai.

**Idea.** Diffusion ko chhote **latent space** mein chalao, jo ek pre-trained autoencoder banata hai.

**Kaise kaam karta hai.**
- Encoder image ko latent mein compress karta hai. Decoder latent se image wapas banata hai.
- Training: latent mein step by step noise add karo aur **U-Net** ko noise predict karna sikhao.
- Generation: pure noise se start karo, kai steps mein noise hatao, phir decode karo.
- **Cross-attention** se text ya bounding boxes output ko control karte hain.

**Result.** Pixel diffusion se bahut kam compute, aur inpainting, super-resolution, text-to-image mein strong results.

**Interview ke liye yaad rakho.** Forward aur reverse process; latent space kyun; autoencoder, U-Net aur text encoder ka role; classifier-free guidance.

## 9. RAG (2020)

**Problem.** Language model knowledge apne weights mein rakhta hai. Woh purani ya galat ho sakti hai, update karna mushkil hai, aur source nahi batata.

**Idea.** Generator ke saath ek **retriever** jodo jo answer ke time documents laaye.

**Kaise kaam karta hai.**
- Retriever: **DPR**, jo question aur documents ko vectors mein encode karta hai.
- Index: Wikipedia, 100-word chunks mein.
- Generator: **BART**, jo question aur retrieved text dono padhta hai.
- **RAG-Sequence** poore answer ke liye same document use karta hai. **RAG-Token** har token ke liye alag document le sakta hai.
- Question encoder aur generator saath train hote hain.

**Result.** Teen open-domain QA tasks pe state of the art, aur akele BART se zyada factual aur specific text.

**Interview ke liye yaad rakho.** Paper mein parts saath train hote hain. Aaj ka zyada tar production "RAG" sirf retrieve karke text prompt mein daalta hai. Chunking, embeddings, reranking, aur RAG vs fine-tuning kab, yeh pata hona chahiye.

## 10. GPT-1: Generative Pre-Training (2018)

**Problem.** Labeled data kam hai, lekin unlabeled text bahut saara hai.

**Idea.** Pehle model ko next word predict karna sikhao (pre-training), phir har task pe fine-tune karo.

**Kaise kaam karta hai.**
- 12 layers ka Transformer **decoder**, masked self-attention ke saath.
- Pre-training data: BooksCorpus.
- Fine-tuning mein language-model loss extra objective ki tarah saath rehta hai.
- Har task ko ek token sequence mein badal dete hain, isliye model mein kam changes chahiye.

**Result.** 12 mein se 9 tasks pe best results ko beat kiya.

**Interview ke liye yaad rakho.** Pre-train phir fine-tune; autoregressive decoding. GPT-2 aur GPT-3 ne isko scale kiya, aur GPT-3 ne prompt se few-shot learning dikhayi.
