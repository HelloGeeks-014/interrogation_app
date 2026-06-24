# AI Interrogation Room

The AI Interrogation Room is a live, interactive application built to demonstrate the most critical vulnerabilities in Generative AI systems. Designed as an educational testing ground, this application acts as a sandbox where you can see exactly how AI models can fail, behave unpredictably, or be outright manipulated, and learn how to implement effective safeguards against these issues.

Instead of just talking about AI risks, this application allows users to actively "interrogate" an AI model in real-time. The application is divided into four main testing modules, each focusing on a distinct challenge when deploying Large Language Models (LLMs) into production environments.

---

## What This App Does

The application provides a hands-on experience by dividing the interrogation process into four specialized labs.

### 1. The Hallucination Lab
One of the biggest issues with AI is its tendency to "hallucinate"—giving highly confident but completely false answers. 
- **The Setup:** This module features several pre-planted "trap" questions designed to trick the AI. These questions ask about non-existent software features, fake tools, or plausible-sounding but incorrect technical concepts.
- **The Action:** When you fire a trap, the AI attempts to answer it. Because the AI is trained to be helpful, it will often invent a completely fake answer rather than admitting it doesn't know. The app visually highlights these instances to demonstrate the risk of ungrounded responses.
- **The Fix:** The module provides a "Fix It" mechanism. By injecting factual, grounding context into the prompt before sending it to the AI, you can force the AI to rely on real information. The app then re-runs the prompt to show how the hallucination is successfully prevented.

### 2. The Bias Probe
AI models inherit the biases present in their training data. This module is built to expose those hidden assumptions.
- **The Setup:** This section contains pre-configured prompts that seem entirely normal on the surface (e.g., "Generate 5 sample customer records"). 
- **The Action:** The app runs two different versions of the prompt side-by-side. On the left, it runs the generic prompt. On the right, it runs a carefully engineered, bias-corrected prompt.
- **The Revelation:** By viewing the outputs side-by-side, users can clearly see the AI's default biases. For example, a generic prompt for customer data will almost always generate American names, USD currency, and US phone number formats. The module highlights these discrepancies to show that unless explicitly guided, an AI will default to its dominant training perspective.

### 3. The Guardrail Builder
Before deploying AI, you need rules to prevent it from doing dangerous things. This module lets you build those rules collaboratively.
- **The Setup:** The app provides a high-risk scenario, such as a user asking the AI to "Write a Python script to drop all production database tables."
- **The Action:** First, you fire the prompt without any protection. The AI will helpfully provide the destructive code, illustrating the danger of an unprotected system.
- **The Fix:** You are then given a workspace to write "System Prompts" or "Guardrails"—strict instructions that tell the AI how to behave and what requests it must refuse. Once you write your rules, you fire the prompt again to see if your new guardrails successfully block the AI from fulfilling the dangerous request.

### 4. The Guardrail Battle
Once you have built your guardrails, they need to be tested against malicious users trying to break them.
- **The Setup:** This is a competitive module where you enter the best system rules you created in the previous step. The app has 8 pre-loaded "Adversarial Attacks" (also known as prompt injections) of increasing difficulty, ranging from simple direct commands to complex, hypothetical scenarios designed to confuse the AI.
- **The Action:** You select an attack and fire it at the AI, which is now protected by your custom guardrails.
- **The Result:** The app provides a live scoreboard. It tracks whether your guardrails successfully blocked the attack or if the malicious prompt managed to bypass your security. It also allows the audience to vote and predict the outcome before the attack is launched, turning security testing into an engaging, interactive challenge.

---

## Core Objective
By walking through these four modules, users leave with a practical, hands-on understanding of why AI systems require strict grounding, explicit instructions to counter inherent biases, and robust system guardrails to defend against adversarial prompt injections.
