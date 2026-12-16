// Link WhatsApp with a QR code and print incoming messages. Read only: it never sends.
// npm install baileys qrcode-terminal   then   node whatsapp-link.mjs
import makeWASocket, { useMultiFileAuthState, DisconnectReason } from 'baileys'
import qrcode from 'qrcode-terminal'

async function start() {
  const { state, saveCreds } = await useMultiFileAuthState('./wa-auth')
  const sock = makeWASocket({ auth: state })
  sock.ev.on('creds.update', saveCreds)
  sock.ev.on('connection.update', ({ connection, lastDisconnect, qr }) => {
    if (qr) { console.log('Scan this in WhatsApp > Linked devices > Link a device:'); qrcode.generate(qr, { small: true }) }
    if (connection === 'open') console.log('Linked. Waiting for messages (read only)...')
    if (connection === 'close') {
      const code = lastDisconnect?.error?.output?.statusCode
      if (code !== DisconnectReason.loggedOut) start(); else console.log('Logged out. Delete ./wa-auth to link again.')
    }
  })
  sock.ev.on('messages.upsert', ({ messages }) => {
    for (const m of messages) {
      const text = m.message?.conversation || m.message?.extendedTextMessage?.text
      if (text) console.log(`${m.pushName || m.key.remoteJid}: ${text}`)
    }
  })
}
start()
