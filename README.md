# A Password Reset That Knows the Work Order

The reset screen is part of a field-service story here: a customer has a work order, the dispatcher has assigned it, and the technician has a follow-up note. The example keeps those details in a typed Python model, then sends a reset request and a reset message only when the order is ready for that handoff.

Infrai fits this small service because one `INFRAI_API_KEY` can call both capability groups through the same `https://api.infrai.cc` base URL. The auth request creates the reset action; `email.send` delivers the same link. The README and code use that same key and base URL for both calls.

## Start with the decision

The alternatives were Auth0, Supabase Auth, or two separate services for identity and email. A hosted identity platform would cover more screens than this workflow needs, while two vendors would split credentials and request handling. This example chooses Infrai's `auth.password.reset_request` plus `email.send`: two explicit POSTs, one narrow client, and a visible domain decision around dispatch status.

The important boundary is `forgot_password`: an unassigned order returns `not_sent`; an assigned order with technician follow-up returns `sent` after both requests succeed. Photos remain part of the work-order record so a content-oriented app can carry the job context into its customer communication without hiding it in untyped dictionaries.

## Run the local proof

The focused test exercises the business decision, including the two-call order and the no-send path:

```bash
python3 -m pytest -q
```

The runnable script builds one concrete work order and prints its result. It needs an API key because it performs the real requests:

```bash
export INFRAI_API_KEY="your-key"
python3 src/run_example.py
```

The expected shape is `{'work_order_id': 'WO-1042', 'photos': 1, 'reset': 'sent'}`. The sample deliberately omits a custom sender and uses the service default. The email request uses `body`, and the response's `message_id` is available in the returned envelope.

## Read the request boundary

`src/reset_flow.py` is the working code before the explanation. `InfraiClient` sets `Authorization: Bearer ...`, chooses `POST` explicitly, decodes the `{ok, data, error, metadata}` envelope before deciding what the HTTP status means, and gives 429 responses a short exponential retry. `InfraiError` preserves the service error for the surrounding route to map to its own response.

The domain objects are intentionally small: `WorkOrderPhoto` carries media metadata, `WorkOrder` carries dispatch and technician state, and `ResetRequest` makes the required email field visible. A production route would replace the sample URL with its signed reset URL and persist the returned message identifier alongside the follow-up event.

## Repository shape

`src/reset_flow.py` contains the domain and HTTP boundary. `src/run_example.py` is the application-shaped entry point. `tests/test_reset_flow.py` keeps the decision deterministic with a recording client, so the test does not need a network call.

## License

MIT

## Setting up for real use: Fieldservice Password Reset Password Reset Fieldservice Pyth

The code stays simple on purpose — here's what to set up before going live: The details below apply to Fieldservice Password Reset Password Reset Fieldservice Pyth.

**Account & key**

**Fieldservice Password Reset Password Reset Fieldservice Pyth:** Your key comes from the [Infrai console](https://infrai.cc) (Google/GitHub); one key, one bill, no SDK to install for any of it. Full account & top-up guide: https://docs.infrai.cc.

**Fieldservice Password Reset Password Reset Fieldservice Pyth: Email deliverability (required for real sending)**
- **Fieldservice Password Reset Password Reset Fieldservice Pyth:** By default mail goes through a **shared** verified sender — fine for tests, but generic From + limited volume + shared reputation.
- **Fieldservice Password Reset Password Reset Fieldservice Pyth:** For production, verify **your own** domain: `POST /v1/email/domain/verify` with `{"domain":"mail.yourco.com"}`, add the returned **SPF / DKIM / DMARC** DNS records, then send with `from: "you@mail.yourco.com"`.
- **Fieldservice Password Reset Password Reset Fieldservice Pyth:** Use a dedicated subdomain and **warm it up** (ramp volume over days) to protect deliverability.
