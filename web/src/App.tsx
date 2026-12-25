import { useEffect, useState } from "react";
import { Activity, Bot, Cloud, Folder, Gauge, Laptop, LockKeyhole, LogOut, Power, Radio, ShieldCheck, Video } from "lucide-react";
import { cloudConfigured, supabase } from "./supabase";

type Device = { id: string; display_name: string; status: string; last_seen_at: string | null; platform: string };
const API = (import.meta.env.VITE_TRINETRA_API_URL as string | undefined)?.replace(/\/$/, "") ?? "";

export default function App() {
  const [session, setSession] = useState<any>(null);
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [mode, setMode] = useState<"signin" | "signup">("signin");
  const [message, setMessage] = useState("");
  const [busy, setBusy] = useState(false);
  const [devices, setDevices] = useState<Device[]>([]);
  const [pairingCode, setPairingCode] = useState("");
  const [pairingExpiry, setPairingExpiry] = useState("");

  useEffect(() => {
    if (!supabase) return;
    supabase.auth.getSession().then(({ data }) => setSession(data.session));
    const listener = supabase.auth.onAuthStateChange((_event, next) => setSession(next));
    return () => listener.data.subscription.unsubscribe();
  }, []);

  async function api(path: string, options: RequestInit = {}) {
    if (!session?.access_token || !API) throw new Error("Configure the API URL and sign in first.");
    const response = await fetch(API + path, {
      ...options,
      headers: { "Content-Type": "application/json", Authorization: "Bearer " + session.access_token, ...(options.headers ?? {}) },
    });
    const body = response.status === 204 ? null : await response.json().catch(() => null);
    if (!response.ok) throw new Error(body?.detail ?? "The request failed.");
    return body;
  }

  async function authenticate() {
    if (!supabase) return;
    setBusy(true); setMessage("");
    try {
      const result = mode === "signup"
        ? await supabase.auth.signUp({ email, password })
        : await supabase.auth.signInWithPassword({ email, password });
      if (result.error) throw result.error;
      if (mode === "signup" && !result.data.session) setMessage("Check your email to confirm your account, then sign in.");
      else setSession(result.data.session);
    } catch (error) { setMessage(error instanceof Error ? error.message : "Sign-in failed."); }
    finally { setBusy(false); }
  }

  async function refreshDevices() {
    try { setDevices(await api("/v1/devices") as Device[]); }
    catch (error) { setMessage(error instanceof Error ? error.message : "Could not load devices."); }
  }

  async function createPairing() {
    setBusy(true); setMessage("");
    try {
      const result = await api("/v1/pairing/sessions", { method: "POST", body: JSON.stringify({ device_name: "My Windows PC" }) });
      setPairingCode(result.code); setPairingExpiry(result.expires_at);
    } catch (error) { setMessage(error instanceof Error ? error.message : "Could not create pairing code."); }
    finally { setBusy(false); }
  }

  useEffect(() => { if (session && API) void refreshDevices(); }, [session]);

  const navigation = [{ label: "Overview", icon: Gauge }, { label: "Devices", icon: Laptop }, { label: "Files", icon: Folder }, { label: "Monitoring", icon: Activity }, { label: "Telegram", icon: Bot }, { label: "Screen recording", icon: Video }, { label: "Power", icon: Power }];
  return (
    <div className="shell">
      <aside className="sidebar">
        <div className="brand"><div className="brand-mark">T</div><div><strong>TRINETRA</strong><small>PERSONAL CONTROL</small></div></div>
        <div className="workspace-label">WORKSPACE</div>
        <nav>{navigation.map(({ label, icon: Icon }, index) => <button className={index === 0 ? "nav-item active" : "nav-item"} key={label} type="button"><Icon size={17}/><span>{label}</span></button>)}</nav>
        <div className="sidebar-bottom"><div className="secure-note"><ShieldCheck size={16}/><span>Private workspace</span></div><small>TRINETRA 2.0 · AUTH & PAIRING</small></div>
      </aside>
      <main className="main">
        <header className="topbar"><div className="breadcrumb">Workspace / Overview</div><div className="top-actions"><span className="cloud-pill"><Cloud size={14}/> Cloud workspace</span>{session && <button className="nav-item" onClick={() => supabase?.auth.signOut()}><LogOut size={15}/> Sign out</button>}</div></header>
        {!session ? <section className="welcome auth-panel"><div><div className="eyebrow">SECURE ACCOUNT</div><h1>{mode === "signin" ? "Welcome back." : "Create your account."}</h1><p>Sign in to pair and manage your own Windows device.</p></div>
          {!cloudConfigured ? <p className="notice">Cloud sign-in is not configured yet. Add the Supabase project URL and publishable key to web/.env.</p> :
          <div className="auth-form"><label>Email<input type="email" value={email} onChange={e => setEmail(e.target.value)} autoComplete="email"/></label><label>Password<input type="password" value={password} onChange={e => setPassword(e.target.value)} autoComplete={mode === "signin" ? "current-password" : "new-password"}/></label><button className="primary-button" disabled={busy || !email || password.length < 8} onClick={authenticate}>{busy ? "Please wait…" : mode === "signin" ? "Sign in" : "Create account"}</button><button className="text-button" onClick={() => setMode(mode === "signin" ? "signup" : "signin")}>{mode === "signin" ? "Need an account? Sign up" : "Already registered? Sign in"}</button></div>}
        </section> : <>
          <section className="welcome"><div><div className="eyebrow">PERSONAL CONTROL CENTRE</div><h1>Good day.</h1><p>Your devices and services, in one place.</p></div><div className="date-chip"><Radio size={15}/> AUTHENTICATED</div></section>
          <section className="connection-card"><div className="connection-icon"><Laptop size={22}/></div><div className="connection-copy"><strong>{devices.length ? devices.length + " registered device(s)" : "No Windows device paired yet"}</strong><span>Pair your own Windows PC using a short-lived one-time code.</span></div><button className="primary-button" onClick={createPairing} disabled={busy || !API}>Pair Windows PC</button></section>
          {pairingCode && <section className="pairing-card"><strong>One-time pairing code</strong><code>{pairingCode}</code><span>Expires: {new Date(pairingExpiry).toLocaleTimeString()}</span><p>On your Windows PC, run <code>py pair.py</code> in the agent folder and enter this code. The agent stores its unique credential in Windows Credential Manager.</p></section>}
          <div className="section-heading"><div><h2>Your devices</h2><p>Only devices paired to your signed-in account appear here.</p></div><button className="text-button" onClick={refreshDevices}>Refresh</button></div>
          <section className="modules-grid">{devices.map(device => <article className="module-card" key={device.id}><Laptop/><div><strong>{device.display_name}</strong><span>{device.platform} · {device.status}{device.last_seen_at ? " · " + new Date(device.last_seen_at).toLocaleString() : ""}</span></div><span className="status pending"><i/>{device.status}</span></article>)}</section>
        </>}
        {message && <p className="notice" role="status">{message}</p>}
        <footer><span><ShieldCheck size={14}/> Secure by design</span><span><LockKeyhole size={14}/> Device credentials are never shown again</span></footer>
      </main>
    </div>
  );
}
