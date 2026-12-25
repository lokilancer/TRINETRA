import {
  Activity, AppWindow, Bot, ChevronRight, CircleHelp, Cloud, FileText,
  Folder, Gauge, HardDrive, Laptop, LockKeyhole, Power, Radio, Settings2,
  ShieldCheck, Video, Wifi,
} from "lucide-react";

const navigation = [
  { label: "Overview", icon: Gauge, active: true },
  { label: "Devices", icon: Laptop },
  { label: "Files", icon: Folder },
  { label: "Monitoring", icon: Activity },
  { label: "Applications", icon: AppWindow },
  { label: "Screen recording", icon: Video },
  { label: "Power", icon: Power },
  { label: "Telegram", icon: Bot },
  { label: "Activity logs", icon: FileText },
  { label: "Settings", icon: Settings2 },
];

export default function App() {
  return (
    <div className="shell">
      <aside className="sidebar">
        <div className="brand"><div className="brand-mark">T</div><div><strong>TRINETRA</strong><small>PERSONAL CONTROL</small></div></div>
        <div className="workspace-label">WORKSPACE</div>
        <nav>{navigation.map(({ label, icon: Icon, active }) => (
          <button className={active ? "nav-item active" : "nav-item"} key={label} type="button">
            <Icon size={17} /><span>{label}</span>{active && <span className="active-dot" />}
          </button>
        ))}</nav>
        <div className="sidebar-bottom"><div className="secure-note"><ShieldCheck size={16} /><span>Private workspace</span></div><small>TRINETRA 2.0 · FOUNDATION</small></div>
      </aside>
      <main className="main">
        <header className="topbar"><div className="breadcrumb">Workspace <ChevronRight size={14} /> Overview</div><div className="top-actions"><span className="cloud-pill"><Cloud size={14} /> Cloud workspace</span><button className="avatar" type="button" aria-label="Account">L</button></div></header>
        <section className="welcome"><div><div className="eyebrow">PERSONAL CONTROL CENTRE</div><h1>Good day.</h1><p>Your devices and services, in one place.</p></div><div className="date-chip"><Radio size={15} /> FOUNDATION PREVIEW</div></section>
        <section className="connection-card"><div className="connection-icon"><Laptop size={22} /></div><div className="connection-copy"><strong>Windows agent not connected</strong><span>Install and configure the TRINETRA Agent to register this device.</span></div><span className="status pending"><i /> Pending setup</span></section>
        <div className="section-heading"><div><h2>System overview</h2><p>Live information will appear after the agent connects.</p></div><span className="muted-label">NO DEVICE DATA YET</span></div>
        <section className="stats-grid">{[
          { label: "CPU usage", icon: Activity }, { label: "Memory", icon: Gauge },
          { label: "Storage", icon: HardDrive }, { label: "Network", icon: Wifi },
        ].map(({ label, icon: Icon }) => (
          <article className="stat-card" key={label}><div className="stat-top"><span>{label}</span><Icon size={17} /></div><strong>—</strong><small>Waiting for agent</small></article>
        ))}</section>
        <div className="section-heading lower"><div><h2>Control modules</h2><p>Modules will become available as they are implemented.</p></div></div>
        <section className="modules-grid">
          <article className="module-card"><Folder /><div><strong>File manager</strong><span>Private uploads and approved folders</span></div><LockKeyhole className="lock" size={15} /></article>
          <article className="module-card"><Bot /><div><strong>Telegram centre</strong><span>Bot connection and command history</span></div><LockKeyhole className="lock" size={15} /></article>
          <article className="module-card"><Video /><div><strong>Screen recording</strong><span>Visible recording with local controls</span></div><LockKeyhole className="lock" size={15} /></article>
          <article className="module-card"><Power /><div><strong>Power manager</strong><span>Confirmed, cancellable schedules</span></div><LockKeyhole className="lock" size={15} /></article>
        </section>
        <footer><span><ShieldCheck size={14} /> Secure by design</span><span><CircleHelp size={14} /> Setup documentation is in the repository</span></footer>
      </main>
    </div>
  );
}
