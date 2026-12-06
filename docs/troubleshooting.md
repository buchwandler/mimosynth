# Troubleshooting

| Symptom                                  | Likely error                 | Action                                                                              |
| ---------------------------------------- | ---------------------------- | ----------------------------------------------------------------------------------- |
| Missing API key                          | `AuthenticationError`        | Set `MIMO_API_KEY` or configure a selected connection profile.                      |
| HTTP 401 or 403                          | `AuthenticationError`        | Check the key and endpoint combination.                                             |
| HTTP 402                                 | `BillingError`               | Check pay-as-you-go balance or Token Plan entitlement.                              |
| HTTP 429                                 | `RateLimitError`             | Respect provider rate limits and retry guidance.                                    |
| 5xx response or network timeout          | `ServiceUnavailableError`    | Check connectivity and retry after a transient failure.                             |
| Provider rejects a long request          | `SynthesisInputTooLongError` | Split text at the caller or orchestration layer. MimoSynth does not split requests. |
| Unknown preset voice                     | `InvalidVoiceError`          | Choose a voice from the current `PRESET_VOICES` catalog.                            |
| Invalid clone reference                  | `InvalidVoiceError`          | Use a readable, non-empty WAV or MP3 within the encoded-size limit.                 |
| `tp-` key with a pay-as-you-go URL       | `ConfigurationError`         | Use a matching Token Plan URL and credential.                                       |
| `sk-` key with a Token Plan URL          | `ConfigurationError`         | Use the pay-as-you-go URL or a Token Plan credential.                               |
| Invalid or missing audio in the response | `BackendError`               | Capture the safe request ID/status and report the provider issue.                   |

MimoSynth exception messages are designed to avoid credential leakage. Do not add API keys or raw credentials to logs, issue reports, profiles, or synthesis metadata.
