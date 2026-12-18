// Worker « originswing-contact » : reçoit le formulaire de contact du site
// et l'envoie par mail (binding send_email « EMAIL », destination vérifiée).
import { EmailMessage } from "cloudflare:email";

const FROM = "formulaire@originswing.fr";
const TO = "destinataire@exemple.fr";
const ORIGINS = ["https://originswing.fr", "https://www.originswing.fr", "https://originswing.pages.dev"];
const SUJETS = {
  cours: "Renseignements sur les cours",
  particulier: "Demande de cours particulier",
  salle: "Demande de location de salle",
};

const b64 = (s) => btoa(String.fromCharCode(...new TextEncoder().encode(s)));
const clean = (v, n = 200) => String(v || "").replace(/[\r\n]+/g, " ").trim().slice(0, n);

function cors(origin) {
  const ok = ORIGINS.includes(origin) || /^https:\/\/[a-z0-9-]+\.originswing\.pages\.dev$/.test(origin || "");
  return {
    "Access-Control-Allow-Origin": ok ? origin : ORIGINS[0],
    "Access-Control-Allow-Methods": "POST, OPTIONS",
    "Access-Control-Allow-Headers": "Content-Type",
    "Vary": "Origin",
  };
}

export default {
  async fetch(req, env) {
    const h = cors(req.headers.get("Origin"));
    if (req.method === "OPTIONS") return new Response(null, { headers: h });
    if (req.method !== "POST") return new Response("Méthode non autorisée", { status: 405, headers: h });
    const json = (o, s = 200) => new Response(JSON.stringify(o), { status: s, headers: { ...h, "Content-Type": "application/json" } });

    let f;
    try { f = await req.json(); } catch { return json({ ok: false, error: "Requête invalide" }, 400); }
    if (f.site) return json({ ok: true }); // champ piège anti-robots

    const type = SUJETS[f.type] ? f.type : "cours";
    const nom = clean(f.nom, 120), email = clean(f.email, 160), tel = clean(f.tel, 40);
    const message = String(f.message || "").trim().slice(0, 5000);
    if (!nom || !/^[^@\s]+@[^@\s]+\.[^@\s]+$/.test(email) || message.length < 5)
      return json({ ok: false, error: "Merci de remplir ton nom, ton e-mail et ton message." }, 400);

    const lignes = [
      `Type de demande : ${SUJETS[type]}`,
      `Nom : ${nom}`,
      `E-mail : ${email}`,
      tel ? `Téléphone : ${tel}` : null,
      f.danse ? `Danse : ${clean(f.danse, 80)}` : null,
      f.niveau ? `Niveau : ${clean(f.niveau, 80)}` : null,
      f.date ? `Date souhaitée : ${clean(f.date, 80)}` : null,
      f.creneau ? `Créneau / durée : ${clean(f.creneau, 120)}` : null,
      f.personnes ? `Nombre de personnes : ${clean(f.personnes, 40)}` : null,
      f.evenement ? `Type d'événement : ${clean(f.evenement, 120)}` : null,
      "",
      "Message :",
      message,
      "",
      "Envoyé depuis le formulaire de contact de originswing.fr",
    ].filter((l) => typeof l === "string");

    const sujet = `[Site] ${SUJETS[type]} · ${nom}`;
    const raw = [
      `From: "Site Origin Swing" <${FROM}>`,
      `To: <${TO}>`,
      `Reply-To: "${nom.replace(/"/g, "")}" <${email}>`,
      `Subject: =?UTF-8?B?${b64(sujet)}?=`,
      `Message-ID: <${crypto.randomUUID()}@originswing.fr>`,
      `Date: ${new Date().toUTCString()}`,
      "MIME-Version: 1.0",
      "Content-Type: text/plain; charset=UTF-8",
      "Content-Transfer-Encoding: base64",
      "",
      b64(lignes.join("\r\n")).replace(/.{76}/g, "$&\r\n"),
    ].join("\r\n");

    try {
      await env.EMAIL.send(new EmailMessage(FROM, TO, raw));
      return json({ ok: true });
    } catch (e) {
      return json({ ok: false, error: "L'envoi a échoué, écris-nous à contact@originswing.fr." }, 500);
    }
  },
};
