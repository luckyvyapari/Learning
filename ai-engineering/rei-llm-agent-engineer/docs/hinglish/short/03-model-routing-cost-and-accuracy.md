# 03. Model Routing: Cost vs Accuracy (Hinglish Short)

- **Goal:** Task ki difficulty ke hisaab se model size choose karke cost aur latency kam karna.
- **Kaise:** Simple tasks chhote fast models (`8B`) pe bhejo, complex reasoning bade models (`70B+`) pe, aur validation fail hone par bade model pe fallback karo.
- **Real-world use case:** 80% routine invoice/classification calls small model se aur sirf 20% edge cases large model se handle karna.
