# Cat Court — Fly.io Hack-mas entry (Ugliest Sweater Award)

Live demo: https://cat-court-capbd.sprites.app

A gloriously tacky personal agent: Xiao Hui the grey-white tabby (IQ 180)
judges your excuses, missing food and undone tasks. Da Ju the orange cat
(IQ: chicken leg) is always the defendant. You leave with a verdict and
one 5-minute action. Cases are logged on the Sprite's persistent disk.

## Why it fits the rules
- **Runs on a Sprite**: stdlib-only Python server (`server.py`, port 8080)
  running as a Sprite service, served at the Sprite's public HTTPS URL.
- **Uses a Sprites connector**: every verdict calls the Fly.io Machines
  connector (read-only) through the Sprites gateway
  (`http://sprite.internal/v1/gateway/custom_api/<connection_id>/v1/apps`)
  to verify the court's infrastructure; the result is stamped into the
  verdict as `court_status`. The Fly token never enters the Sprite —
  the gateway attaches it. `GET /health` reports the connector.
- Optional model upgrade: set `OPENROUTER_GATEWAY_URL` to a Sprites
  OpenRouter connector gateway and verdicts are model-generated
  (`CAT_COURT_MODEL`, default `openrouter/free`); without it, local
  cat law keeps the demo alive.
- Built during Hack-mas (Dec 26, 2026 – Jan 1, 2027).

## Run it
Locally:
```bash
python3 server.py   # http://localhost:8080
```

On a Sprite:
```bash
sprite create -o <org> cat-court
# copy server.py + index.html into the Sprite, then inside it:
sprite-env services create cat-court --cmd python3 --args server.py \
  --http-port 8080 --dir /home/sprite/catcourt
sprite config update -s cat-court --url-auth public
```
Enable the Fly.io Machines connector in the dashboard
(Connectors → Fly.io Machines → name prefix `cat-court`, read-only).

## Submission text
Cat Court is a personal agent that lives on a Sprite: Xiao Hui, a tabby
judge with IQ 180, hears your excuses and undone tasks, convicts Da Ju the
orange cat (IQ: chicken leg) every single time, and sentences you to one
5-minute action. Every verdict is verified through the Sprites Fly.io
Machines connector via the gateway, so no token ever touches the Sprite;
cases persist on its disk. Deliberately dressed as the ugliest holiday
sweater on the internet.
