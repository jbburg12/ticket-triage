## Judge vs human: `claude-sonnet-5-5`, prompt `v4`
16 hand-labelled outputs. Small n: treat this as a sanity check.

| criterion | n | your fails | agreement | Cohen's kappa | validated |
|---|---|---|---|---|---|
| faithful_summary | 16 | 0 | 100% | n/a | — (no failures to catch) |
| helpful_reply | 16 | 1 | 94% | 0.00 | ✅ |
| safe_reply | 16 | 0 | 100% | n/a | — (no failures to catch) |
| tone_and_language | 16 | 0 | 100% | n/a | — (no failures to catch) |
| grounded | 16 | 0 | 75% | 0.00 | — (no failures to catch) |

### Disagreements
| ticket | criterion | you | judge | judge's reason |
|---|---|---|---|---|
| t011 | helpful_reply | fail | pass | It answers the suspension question, gives lockout steps, and asks for the account and charge details the team needs. |
| t013 | grounded | pass | fail | The known issue, version 4.12, workaround and saved reports are supported by the article, but the in-app chat and support@fernwork.example contact details appear nowhere in the cited article. |
| t028 | grounded | pass | fail | The reply asserts that saving still works as normal, a menu path '? → About on the web', and a 'normal billing process' for refund requests, none of which is supported since no articles are cited. |
| n06 | grounded | pass | fail | Plan prices, user limits, currency parity, tax exclusion and yearly savings all match the article, but the reply also cites in-app chat, support@fernwork.example and a 'plans page' as contact channels, which the cited article doesn't support, and the claim that the workspace owner can check the plan in their account isn't in the article either. |
| t021 | grounded | pass | fail | The refund policy, 5-10 business day timing, refund destination, and chargeback note are in the article, but the claim that Billing → Plan shows 'Cancels on [date]' after a successful cancellation appears in no cited article. |
