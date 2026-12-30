---
name: film-studio-auth
description: Sign in to Flowcy for Film Studio (FlowcyCut), check filmstudio-core model access, recover failed generation, or handle credential and credit errors. Use before submitting a paid video, image, music or narration take.
---

# Film Studio authentication and generation

Local editing, MotionSwift animation and rendering work offline. Skip login for those tasks. Check `filmstudio-core --version` and `filmstudio-core schema`. If missing, use the Mac app's **Install Command-Line Tool** command or follow the [standalone installation instructions](https://github.com/rxtech-lab/film-workflow/blob/main/docs/filmstudio-core.md). Keep the app bundle or Linux renderer directory intact.

## Select one credential source

- Scripts default to `--auth env`. Use an existing `FLOWCY_ACCESS_TOKEN` from the host's secret store. The host refreshes it. Never print tokens, put them in commands or request them in chat.
- For interactive sign-in run `filmstudio-core auth login` and let the user finish browser OAuth. Use `--auth standalone` on **each** later Flowcy call. An existing app sign-in alone does not select this mode.
- Linux supports `auth login --no-browser` and `auth logout`. The latter removes the saved login for this configuration. If the OAuth client rejects `http://127.0.0.1:53682/callback`, use an already configured environment token or a client registered for that callback.
- A JSON-RPC host can initialize with `auth.mode` set to `host` and send `auth.setToken` over that connection. The desktop MCP token is separate. Keep the normal Flowcy endpoint `https://flowcy.dev`.

Verify without generating. Set `auth=standalone` instead for a browser login. Match `capability` to `video`, `image`, `music` or `speech` (narration).

```sh
set -eo pipefail
auth=env
capability=video
filmstudio-core models list --auth "$auth" --capability "$capability" | jq -e '.models[] | {id, provider}'
```

## Estimate one take

Use `film` for the absolute package path, `item` for the prepared footage item's `id` and `kind` for `video`, `image`, `music` or `narration`. Respect any specified model by passing `--model` on the estimate too. Stop on errors.

```sh
estimate=$(filmstudio-core generate "$kind" --film "$film" --auth "$auth" \
  --footage-id "$item" --estimate)
model=$(printf '%s\n' "$estimate" | jq -er 'select(.submitted == false) | .model')
printf '%s\n' "$estimate" | jq '{model, credits, submitted}'
```

Generation spends real plan credits. Confirm the model, content and cost are authorized. If approval is missing, present the estimate and wait. Set `cap` to the authorized integer credit limit for this take, accounting for prior spending. One-shot budgets reset between calls. A persistent client can set `initialize.params.maxCredits` for a session budget. Caption jobs are separate.

## Submit once and recover

Generate a fresh UUID **once per intended take**. Record it with the film, item, model and cap before submitting. Reuse that key for the same request.

```sh
key=$(uuidgen)
printf '%s\n' "$key"
```

```sh
take=$(filmstudio-core generate "$kind" --film "$film" --auth "$auth" \
  --footage-id "$item" --model "$model" --max-credits "$cap" --idempotency-key "$key")
printf '%s\n' "$take" | jq -e '{takeID, sourceID, reused}'
```

Use the returned `sourceID` for the timeline. On interruption, inspect `filmstudio-core generate status --film "$film" --auth "$auth" --footage-id "$item"` and `footage list`. Wait for a running request. For an accepted, interrupted video or music job with a pending handle, resume it.

```sh
filmstudio-core generate resume --film "$film" --auth "$auth" \
  --footage-id "$item" --idempotency-key "$key" --max-credits "$cap"
```

Exit 4 means refresh or sign in again using the selected mode. Exit 5 means stop and resolve billing or the cap. If status is uncertain, reconcile the takes before retrying with the same key and unchanged inputs. Never automatically submit a new take or increase a cap.
