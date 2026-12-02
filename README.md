# SecureVault – encrypted file upload/download

Django + Gunicorn + PostgreSQL behind an Nginx TLS reverse proxy, all in Docker Compose.
Every uploaded file is encrypted with **AES-256-GCM** (streaming, chunked, envelope encryption) before it touches disk.

```
Browser ──HTTPS 443──▶ mynginx ──HTTP (internal net)──▶ django-web (Gunicorn:8000) ──▶ db (PostgreSQL)
         HTTP 80 → 301                                        │
                                                              └──▶ file_data volume (ciphertext only)
```

Only `mynginx` publishes ports. `django-web` only `expose`s 8000 to the Compose network; `db` sits on an
`internal: true` network with no route to the outside; the ciphertext volume is mounted only into `django-web`.

## Folder structure

```
.
├── docker-compose.yml          3 services, 2 networks, 2 volumes, 1 secret
├── .env.example                template for .env (Django secret, DB password, hosts, limits)
├── nginx/
│   ├── nginx.conf              HTTP→HTTPS, TLS, security headers, rate limit, 1 GB limit
│   ├── proxy_django.conf       shared proxy settings (streaming, no buffering, real-IP headers)
│   └── certs/                  server.crt / server.key (generated, git-ignored)
├── secrets/master_key.txt      AES master key = Docker secret (generated, git-ignored)
├── scripts/
│   ├── gen_certs.sh            self-signed certificate (with SANs)
│   ├── gen_secrets.sh          master key + .env with random secrets
│   ├── make_submission.sh      builds dist/securevault-submission-*.zip (no secrets/certs/data)
│   ├── benchmark.py            end-to-end upload/download benchmark + matplotlib charts (see Benchmarks)
│   ├── requirements-bench.txt  matplotlib (charts only)
│   └── show_ciphertext.sh      DEMO: hexdump a stored file to show it is ciphertext
└── app/
    ├── Dockerfile  entrypoint.sh  requirements.txt
    ├── tailwind/               package.json + lockfile + config + input.css; Docker builds tailwind.css and
    │                           copies the self-hosted IBM Plex fonts (copy-fonts.js) from it
    ├── config/                 settings.py (security settings), urls.py, wsgi.py
    └── vault/
        ├── crypto.py           ★ envelope encryption, chunked AES-GCM (read this first)
        ├── validators.py       extension whitelist + magic bytes + filename cleaning
        ├── views.py            upload / list / details / download / delete, auth views
        ├── models.py           EncryptedFile (crypto metadata), AuditLog
        ├── audit.py  signals.py  audit helper, login/logout events, login lockout counter
        ├── management/commands/tamper_file.py   DEMO: corrupt a ciphertext
        ├── management/commands/bench_crypto.py  encrypt/decrypt-only timing (real crypto.py, no network)
        ├── benchutil.py        sizes, statistics, CSV and CPU/RAM detection shared by the benchmark tools
        ├── templates/  static/vault/{upload.js,app.js}
        └── tests.py            34 tests (crypto, validators, ownership, tamper, rate limit…)
```

## Run it (Ubuntu VM)

```bash
sudo apt install -y docker.io docker-compose-v2 openssl     # if not installed
VM_IP=192.168.1.50                                           # your VM's IP or hostname
./scripts/gen_secrets.sh $VM_IP          # secrets/master_key.txt + .env (random values)
./scripts/gen_certs.sh   $VM_IP          # nginx/certs/server.{crt,key}
docker compose up -d --build
docker compose exec django-web python manage.py createsuperuser   # optional: /admin/ to view the audit table
```

Open `https://<VM_IP>/` (accept the self-signed certificate warning) and register a user.
HTTP on port 80 redirects to HTTPS.

The Tailwind stylesheet is compiled during `docker build` (a throw-away Node stage; the final image has no Node),
so the VM needs internet access to the npm registry at build time only. Nothing is loaded from a CDN at runtime:
the stylesheet and the IBM Plex fonts (Sans for UI, Serif for titles, Mono for hashes/nonces) are served from `/static/`.

Build the submission ZIP (excludes `.env`, `secrets/`, `nginx/certs/`, storage data, `__pycache__`, and fails if any
real secret value is found inside): `./scripts/make_submission.sh` → `dist/securevault-submission-<timestamp>.zip`.

Run the test suite in a local virtualenv (the container's filesystem is read-only):

```bash
python3 -m venv .venv && . .venv/bin/activate && pip install -r app/requirements.txt
cd app && DJANGO_SECRET_KEY=x USE_SQLITE=1 python manage.py test vault
```

**Back up `secrets/master_key.txt`.** Lose it and every file is permanently unrecoverable (that is the point).

## Demo script (≈5 minutes)

1. **Upload** a PDF/ZIP by drag-and-drop → progress bar → "encrypted ✔".
2. Click **Details**: algorithm, base nonce, wrapped key, original vs encrypted size (+16 bytes per chunk), first 64 bytes on disk (random-looking, no `%PDF`).
3. **Show ciphertext on the server:** `./scripts/show_ciphertext.sh` (lists files) then `./scripts/show_ciphertext.sh <file_id>`.
4. **Download** → the original file, byte-identical.
5. **Tamper:** `docker compose exec django-web python manage.py tamper_file <file_id>` → download again → **rejected**, nothing sent; see the `Download failed` row on the *Activity* page. Run the same command again to undo (XOR twice), or try `--truncate 16`.
6. **Ownership:** log in as a second user, paste the first user's `/files/<id>/download/` URL → **404**. The attempt is recorded as `Failed access` under the *second* user (their Activity page, and the full table in `/admin/` for a superuser).
7. **Rate limit:** 5 wrong passwords → the 6th attempt gets `429` even with the right password, logged as `LOGIN_BLOCKED`. (Test it from a second machine, or wait 15 min, or you'll lock your own IP out of the demo.)

## Benchmarks (for the technical report)

Two complementary measurements, 5 runs each for 10 MB, 100 MB, 500 MB and 1 GB (decimal units;
**1 GB = 1,000,000,000 bytes**, under the app's 1 GiB limit). All results are mean and **sample**
standard deviation (n-1), written to CSV together with the CPU model, core count and RAM of the machine.

| Tool | Measures | Runs on |
|---|---|---|
| `scripts/benchmark.py run` | upload and download **through the whole stack** (TLS, Nginx, Gunicorn, Django, AES-GCM, disk). Download verifies SHA-256; every file is deleted through the app afterwards | your Mac, against `https://192.168.64.2` |
| `manage.py bench_crypto` | **encryption and decryption only**, using the real `vault/crypto.py` functions, no network, no database | inside `django-web` on the VM **and** directly on the Mac |

Setup on the Mac (once). The network benchmark needs only the standard library; charts need matplotlib and
`bench_crypto` needs Django + cryptography:

```bash
python3 -m venv .venv && . .venv/bin/activate
pip install -r app/requirements.txt -r scripts/requirements-bench.txt
```

1. **End to end (VM, run from the Mac).** Use a dedicated test account (`--register` creates it on first use).
   The password is read from `BENCH_PASSWORD` (or prompted) so it never lands in the command line.
   Disk needed locally: about 1 GB (one test file at a time). Allow roughly 15-60 minutes depending on the link.
   ```bash
   BENCH_PASSWORD='choose-a-test-password' python3 scripts/benchmark.py run \
       --base-url https://192.168.64.2 --username benchuser --register --label vm
   ```
   Output: `bench_out/network_summary.csv`. Quick trial: add `--sizes 10MB,100MB --runs 2`.
2. **Crypto only, on the VM** (in the container; the CSV goes to stdout, progress to stderr):
   ```bash
   mkdir -p bench_out
   docker compose exec -T django-web python manage.py bench_crypto --label vm \
       --tmpdir /data/files --csv - > bench_out/crypto_vm.csv
   ```
   `--tmpdir /data/files` puts the temporary ciphertext on the real-disk volume (the container's `/tmp` is RAM).
   The temp file is removed after every run; it needs about 1 GB free on that volume.
3. **Crypto only, on the Mac** (physical machine):
   ```bash
   cd app && DJANGO_SECRET_KEY=x USE_SQLITE=1 python manage.py bench_crypto --label physical \
       --csv ../bench_out/crypto_physical.csv && cd ..
   ```
4. **Charts** (PNG, 200 dpi, bars = mean, error bars = std dev, log time axis):
   ```bash
   python3 scripts/benchmark.py plot --network bench_out/network_summary.csv \
       --crypto bench_out/crypto_vm.csv bench_out/crypto_physical.csv
   ```
   Produces `bench_out/charts/network_upload_download.png` (time and throughput),
   `crypto_encrypt_decrypt.png` (one panel per machine) and `crypto_vm_vs_physical.png`.
   Each script prints the CPU model, core count and RAM first, and the CSV rows repeat them. If a Linux/ARM VM only
   reports a hardware id instead of a CPU name, set the real one yourself: `BENCH_CPU_MODEL="Apple M4 (UTM, 4 vCPU)"`
   (in the container: `docker compose exec -T -e BENCH_CPU_MODEL="..." django-web python manage.py bench_crypto ...`).

What is and is not timed (say this in the report):
- **Upload** = first request byte to last response byte, so it includes network, Nginx, server-side encryption and the
  disk write. **Download** = request to last byte, including the server's up-front integrity pass (the app decrypts twice:
  verify, then stream). Local file reads (upload) and SHA-256 hashing (download) are measured and excluded; the TLS
  handshake happens before the timer. `bench_crypto` excludes disk writes/reads and plaintext comparison.
- Fresh random key and nonce per run, as in the app. Warm-up: one untimed 1 MB cycle (`--no-warmup` to skip).
- Keep the conditions equal: Mac plugged in, no heavy background apps, VM otherwise idle, same number of VM cores.
  Record the UTM VM's core and RAM allocation (the VM run prints them). The first VM run after boot is often slower.
- The script disables TLS verification because the VM certificate is self-signed. That is confined to `benchmark.py`.
- Expect crypto-only throughput (GB/s with AES hardware instructions) to be far above end-to-end throughput: the
  difference is the cost of TLS, HTTP, Python and disk, which is itself a finding for the report.

## Encryption design (the part to defend)

| Item | Choice |
|---|---|
| Cipher | AES-256-GCM (`cryptography.hazmat…AESGCM`) – authenticated encryption |
| Key hierarchy | random 256-bit **data key per file** → wrapped (AES-256-GCM) by the **master key** |
| Master key | Docker secret `/run/secrets/master_key` (or `MASTER_KEY` env for dev), base64, validated at startup; never in image, DB or the file volume |
| Chunking | 1 MiB plaintext per chunk, so a 1 GB file needs ~2 MiB RAM, not 1 GB |
| Nonce (96 bit) | 8 random bytes (stored in DB) ‖ 32-bit chunk counter → unique per chunk |
| AAD per chunk | `file_uuid ‖ chunk_index (64-bit) ‖ is_final (1 byte)` |
| Wrapped-key AAD | `"wrap:" ‖ file_uuid` |
| Stored in DB | base nonce, wrapped key, wrap nonce, sizes, chunk size/count, algorithm, master-key version |
| On disk | `<uuid>.enc` in a private volume = `chunk₀‖tag₀‖chunk₁‖tag₁…`; no header, no original name |

### Why each decision (likely Q&A)

- **Why envelope encryption instead of one key for everything?** A per-file key limits blast radius (compromise of one key = one file), keeps the GCM "never reuse (key, nonce)" rule trivially satisfied, and allows **master-key rotation by re-wrapping 48-byte keys** (`master_key_version` column) instead of re-encrypting terabytes. It is also how AWS KMS / GCP KMS do it, so the master key could later move into a KMS/HSM without touching the file format.
- **Why is it safe to store the nonce in the DB?** Nonces must be *unique*, not secret. Compromise of DB alone gives wrapped keys + nonces, useless without the master key; compromise of the disk alone gives only ciphertext. An attacker needs the DB **and** the secret **and** the volume.
- **Why not encrypt the whole file at once?** GCM in one shot needs the whole file in RAM (1 GB × workers) and GCM has a hard limit of ~64 GiB per nonce. Chunking bounds memory and makes the nonce scheme explicit.
- **How do you stop reordering / truncation / chunk swapping?** The chunk index is both in the nonce and in the authenticated AAD, so moving chunk 3 to position 2 fails the tag. The *final* chunk is sealed with `is_final=1`: if an attacker drops the tail, the new last chunk was sealed with `is_final=0` and fails; appending data also fails. The file UUID in the AAD stops a valid chunk being transplanted into another file. (`tests.py` has a test for each.)
- **No partial data on failure, even for 1 GB streamed files?** Download is two-pass: pass 1 authenticates *every* chunk and discards the plaintext (constant memory); only if it passes does pass 2 stream-decrypt to the client. Pass 2 re-authenticates each chunk (in case the file changes in between) and the response has an exact `Content-Length`, so an aborted stream is seen by the client as an incomplete download, never as a "complete" shorter file. Cost: one extra sequential read + AES pass (AES-NI makes this cheap). Alternative considered: decrypt to a temp file first – rejected because it would put plaintext on disk.
- **Does plaintext ever hit the disk?** No. The browser sends the raw file as the request body (not multipart, which Django would spool to `/tmp`), Nginx has `proxy_request_buffering off`/`proxy_buffering off` (so it doesn't spool to its temp dir), and Django encrypts chunk-by-chunk straight into `<uuid>.part`, then atomically renames to `.enc`. The container root FS is read-only; `/tmp` is a tmpfs.
- **Why GCM nonce = random prefix + counter rather than fully random 96-bit?** Random 96-bit nonces collide with non-negligible probability after ~2³² uses *per key*. Here every chunk under a key has a different counter, so uniqueness is guaranteed by construction (and the key is per-file anyway).
- **What does "delete" do?** Removes the DB row first (this destroys the wrapped key → *crypto-shredding*: even if blocks linger on disk or in a backup of the volume, they are undecryptable), then unlinks the file.
- **How is ownership enforced?** One function, `get_owned_file()`, runs `filter(pk=…, owner=request.user)` for details/download/delete. A foreign file and a non-existent file are indistinguishable (404), and the attempt is audit-logged as `ACCESS_DENIED`. IDs are random UUIDs as a second layer, but the check is the control.
- **Validation:** extension whitelist **and** magic bytes on the first chunk (PDF `%PDF-`, PNG, JPEG, GIF, ZIP/Office `PK\x03\x04`, MP4 `ftyp`; `.txt/.csv` must be NUL-free UTF-8). Files are always served as `application/octet-stream` + `attachment` + `nosniff`, so an uploaded HTML/SVG can't execute in our origin. Magic bytes prove the *start* of the file only; this is not malware scanning (see limitations).
- **Size limit, twice:** Nginx `client_max_body_size 1g` (on `/files/upload/` only; every other URL is capped at 1 MB) rejects early; Django checks `Content-Length` and also counts bytes as they stream (a lying client can't exceed it).
- **Timeouts for 1 GB over a slow link:** Nginx's `client_body_timeout`, `proxy_send_timeout`, `proxy_read_timeout` and `send_timeout` are *idle gaps between two reads/writes*, not total durations, so a slow-but-steady transfer never hits them; they are set to 3600 s only on the upload and download routes (everything else: 15–60 s, so slow-body attacks on other URLs are cut off). Gunicorn `--timeout 3600` is a worker-*heartbeat* limit; with `gthread` the heartbeat comes from the main thread, so long requests don't trip it (tested: a 12 s upload survived `--timeout 5`). The download route's 3600 s `proxy_read_timeout` also covers the silent integrity pass before the first byte.
- **Rate limiting, twice:** Nginx `limit_req` (30/min per IP on login URLs) + Django lockout after 5 failed logins per IP in 15 min, counted from the audit table so it works across all Gunicorn workers without Redis. Lockout is per-IP (not per-username) so an attacker can't lock a victim out of their own account.
- **Why can Django trust `X-Real-IP`?** Two layers: Nginx *overwrites* the header with `$remote_addr`, and Django honours it **only if the TCP peer is the Nginx container** (`TRUSTED_PROXY_HOSTS=mynginx`, resolved via Docker DNS, cached 30 s, fails closed; optional `TRUSTED_PROXY_CIDRS`). Anyone else's header is ignored, and a value that isn't a single valid IP falls back to the peer address. Without this, every user would appear as the Nginx container's IP and one attacker's failed logins would lock out everyone.
- **Cookies/CSRF:** `Secure`, `HttpOnly`, `SameSite=Lax`, `__Host-` prefixed cookies; CSRF middleware on every POST, including the XHR upload (token sent in `X-CSRFToken`); `DEBUG=False`; secrets only from `.env`/Docker secret.
- **UI design:** a single warm light theme with a restricted colour palette (`tailwind.config.js` replaces Tailwind's defaults, so only the named roles exist; text contrast is 5.2:1 or better), hairline rules instead of boxed cards, one accent (green = encrypted/verified, also the focus ring), red only for failures, no gradients/glass/decorative shadows, themed focus/selection/scrollbars, `prefers-reduced-motion` respected, rows stack on phones. Rules taken from the Impeccable design skill (github.com/pbakaus/impeccable).
- **CSP:** `default-src 'self'; script-src 'self'; style-src 'self'; …; frame-ancestors 'none'; object-src 'none'`. No external hosts and no `'unsafe-inline'`: our JS is in `/static`, and Tailwind is compiled to a static CSS file at build time. The progress bar sets `element.style.width` from JS, which CSP permits (it only blocks inline `style=""` attributes/`<style>` in markup). Django's `/admin/` is served under the same CSP; if a widget there loses a bit of cosmetic styling, that is the cost of the strict policy.
- **Why a Docker secret and not an env var for the master key?** Env vars leak via `docker inspect`, `/proc/<pid>/environ`, crash dumps and child processes; a secret is a file in a tmpfs-like mount visible only to this container. (Honest caveat: with plain Compose it's a bind mount of `secrets/master_key.txt`, protected by host file permissions – Swarm/Kubernetes/KMS would be stronger.)
- **Audit log:** `UPLOAD, DOWNLOAD, DELETE, ACCESS_DENIED, DOWNLOAD_FAILED, UPLOAD_REJECTED, LOGIN, LOGIN_FAILED, LOGIN_BLOCKED, LOGOUT, REGISTER` with user, username snapshot, IP, file id/name, timestamp. File id is a plain UUID, not a FK, so records survive file deletion; the admin view is read-only.

## Known limitations (say these before they ask)

- A compromised **running** `django-web` container has the master key in memory and can decrypt everything; encryption-at-rest protects against stolen disks/backups/DB dumps, not a fully compromised app. A KMS/HSM would narrow that.
- Client IP comes from Docker's NAT: on Ubuntu with IPv4 the real source address is preserved; connections arriving over IPv6 through Docker's userland proxy may show the bridge gateway instead. Test your lockout demo from another machine.
- Self-signed certificate: browsers warn; there is no real identity assurance. HSTS is only honoured by browsers once they have seen a *trusted* certificate.
- No malware scanning, quotas, or e-mail verification; registration is open to anyone.
- File *names*, sizes and upload times are stored in plaintext in the DB (only contents are encrypted).
- `tamper_file` is a demo helper – delete it before any real deployment.
- Single-node; no key rotation tool is included (the schema supports it via `master_key_version`).
- I could not run the full Docker stack in my environment (no Docker daemon). Verified locally instead: 30 passing tests; a 300 MB upload/download through a real Gunicorn (flat memory, SHA-256 match); the Tailwind build; the UI rendering and uploading under the strict CSP in a browser; `docker compose config`. **Not verified:** `nginx.conf` syntax, the multi-stage `docker build`, and the real Nginx→Gunicorn path. Run `docker compose up -d --build` once and check `docker compose logs mynginx django-web` before your demo.
