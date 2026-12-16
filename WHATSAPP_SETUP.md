# WhatsApp + AI assistant setup (OpenClaw, then Baileys)

Use this to let an AI assistant **read and draft replies** to your own WhatsApp chats. You approve and send.

> **Read first:** WhatsApp's Terms of Service ban "bulk messaging, auto-messaging, auto-dialing, and the like"
> (whatsapp.com/legal/terms-of-service). Never send bulk or automated cold messages: numbers get banned.
> Use a spare number while you learn. Message new people one by one, yourself.

## Step 1. Install OpenClaw (the AI assistant)

OpenClaw is free and open source (github.com/openclaw/openclaw, MIT).

- **Windows (PowerShell):** `iwr -useb https://openclaw.ai/install.ps1 | iex`
- **Mac or Linux:** `curl -fsSL https://openclaw.ai/install.sh | bash`

The installer starts onboarding. If you installed with npm instead, run `openclaw onboard --install-daemon`.
Finish the wizard (it connects your AI model and opens the Control UI).

## Step 2. Connect WhatsApp in OpenClaw

Open the Channels page of the docs (docs.openclaw.ai/channels), pick WhatsApp, and follow it. When it shows a **QR code**:
on your phone open WhatsApp, Settings, Linked devices, Link a device, and scan it.

New people who message you must be approved: `openclaw pairing approve whatsapp <code>`.

## Step 3 (optional, for developers). Baileys, the WhatsApp Web library

Baileys (github.com/WhiskeySockets/Baileys) is the open source library for the WhatsApp Web API. Use it if you want to
build your own small tool.

1. Clone it to read the code and examples: `git clone https://github.com/WhiskeySockets/Baileys`
2. To use it in your own project, install it from npm (the Baileys README says you don't need the clone for this):
   `npm install baileys qrcode-terminal`
3. Run `node whatsapp-link.mjs` from this kit. It prints a **QR code** in your terminal: scan it from WhatsApp,
   Linked devices. It then shows your incoming messages. It does not send anything.

## Good uses
- Draft replies in your style, you send them.
- Summarise long group chats.
- Remind you to follow up with leads who replied to your emails.
