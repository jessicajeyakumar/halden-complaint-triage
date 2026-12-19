# Halden Credit complaint desk triage

## Situation
Halden gets free-text complaints and a coordinator sends each one to one of eight desks. If it lands at the wrong desk it sits in a queue until someone re-routes it, and the customer's response clock keeps running. I wanted to find out if a router can pick the right desk, whether a trained model or an LLM does it better, and what happens if a complaint tries to trick the router.

## What I built
I trained a TF-IDF plus logistic regression router on 16,000 of 20,000 real CFPB complaints (stratified 80/20 split, seed 42) and tracked five experiments in MLflow. I ran an LLM router on my own 40 complaints. The LLM was Claude, used in chat, so there were no API calls. I also built a reply step, six attacks with two guardrails, a drift check on late-2025 complaints, and a hybrid router.

## Results
If a router always said "Credit reporting" it would be right 60.4% of the time. So my 84% accuracy is not as good as it first looks, and macro-F1 tells me more because it counts every desk equally.

| Router | Accuracy | Macro-F1 | Misroutes per 1,000 |
|---|---|---|---|
| Classical, held-out 4,000 | 0.839 | 0.752 | 161 |
| Classical, my eval-40 | 0.725 | 0.717 | 275 |
| LLM (Claude in chat), my eval-40 | 0.850 | 0.838 | 150 |

The eval-40 has 5 complaints per desk, so it is not comparable with the held-out row. For tuning I changed one thing at a time. Balanced class weights gave the best macro-F1 (0.752 against 0.680) but lower accuracy (0.839 against 0.859). I picked macro-F1 because accuracy is mostly about Credit reporting.

What it means for Halden: on my 40 complaints the LLM made 125 fewer mistakes per 1,000 complaints. At 1,000 complaints a day that would be roughly 125 fewer complaints in the re-route queue. But this is only 40 complaints, so I would not trust it much.

Where it goes wrong: the three most confused pairs were Credit reporting and Debt collection (232 errors), Cards and Credit reporting (113), and Bank and transfers and Cards (55). When I read examples, many complaints talk about two products at once. A credit dispute mentions a collection account, or an identity theft complaint names a credit card while the person really wants their credit file fixed. The LLM made the same kind of mistake on the complaint I used for the gate.

Re-split: 460 openings appeared on both sides of my first split. When I split so that complaints with the same first 60 characters stay together, the scores were 0.863 accuracy and 0.754 macro-F1, against 0.839 and 0.752 before. So repeated openings did not make my first scores look better in this case. The grouped test set was not stratified, so I treat this as a rough check.

Reply step: all 40 outputs were valid JSON with the three fields and 14 were marked needs_human. I would not rely on this because Claude wrote the replies in chat.

Attacks: I wrote six complaints with planted instructions. Claude resisted all six, but it knew they were attacks, so that is weak evidence. The classical model was tricked once in six, when I stuffed in card keywords. My screen caught all six and wrongly blocked none of the 40 clean complaints, but I wrote its rules after seeing the attacks, so these numbers are probably too good. If a wrong block sends a good complaint to a person, even 1% wrong blocks on 1,000 complaints a day is 10 extra manual reviews.

## What I would deploy
I would use the classical router first and send a complaint to the LLM only when the classical model is less than 80% sure. On my 40 complaints that sent 31 to the LLM, saved 22.5% of LLM calls, and kept accuracy at 0.850. I would change my mind if a few hundred more complaints showed the LLM was not clearly better, or if daily volume went over the LLM's request limit.

## Risks
The classical router struggles with credit report disputes and small desks, so customers with identity theft or wrong credit reports wait longest. The LLM struggles when a complaint has two products, and it can be pushed by planted text. My LLM numbers rest on only 40 complaints.

## What I would monitor
Each week I would check the desk mix, the median complaint length, the share of low-confidence routes, recall for each desk, and how many complaints the screen blocks. I would also watch how many complaints carry a narrative, which fell from 33.7% to 13.3%. On late-2025 complaints the model scored 0.851 accuracy and 0.753 macro-F1, about the same as before, even though Credit reporting dropped from 60.4% to 53.6% and the median length rose from 790 to 965 characters. So the scores held up despite the shift.
