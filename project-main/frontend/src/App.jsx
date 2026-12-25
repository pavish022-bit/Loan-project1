import React, { useMemo, useState } from "react";
import {
  LayoutDashboard, ClipboardList, FilePlus2, BrainCircuit, Settings,
  Search, Bell, ChevronDown, ArrowUpRight, ArrowDownRight, Wallet,
  Users, CheckCircle2, Clock3, XCircle, Menu, X, ShieldCheck,
  Activity, CircleHelp, Send, Sparkles, FileText, TrendingUp
} from "lucide-react";
import {
  AreaChart, Area, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer,
  PieChart, Pie, Cell
} from "recharts";
import { predictLoan } from "./services/api";

const trend = [
  { month: "Jan", applications: 32 }, { month: "Feb", applications: 45 },
  { month: "Mar", applications: 39 }, { month: "Apr", applications: 58 },
  { month: "May", applications: 51 }, { month: "Jun", applications: 72 },
  { month: "Jul", applications: 64 }, { month: "Aug", applications: 86 },
  { month: "Sep", applications: 78 }, { month: "Oct", applications: 94 },
  { month: "Nov", applications: 88 }, { month: "Dec", applications: 108 }
];
const distribution = [
  { name: "Approved", value: 62, color: "#18a879" },
  { name: "Pending", value: 24, color: "#e7a23b" },
  { name: "Rejected", value: 14, color: "#e16d73" }
];
const initialRows = [
  { id: "LN-2025", name: "Arun Kumar", type: "Home loan", amount: "₹18,00,000", date: "Today, 10:42 AM", status: "Approved" },
  { id: "LN-2024", name: "Priya Sharma", type: "Personal loan", amount: "₹4,50,000", date: "Today, 09:18 AM", status: "Pending" },
  { id: "LN-2023", name: "Rahul Das", type: "Business loan", amount: "₹12,00,000", date: "Yesterday", status: "Rejected" },
  { id: "LN-2022", name: "Meena S", type: "Education loan", amount: "₹8,00,000", date: "Yesterday", status: "Approved" }
];

function Status({ value }) {
  const cls = value.toLowerCase();
  return <span className={`status ${cls}`}><i />{value}</span>;
}
function Metric({ title, value, change, positive, icon: Icon, tone }) {
  return <article className="metric card">
    <div className="metric-top"><span>{title}</span><span className={`metric-icon ${tone}`}><Icon size={19}/></span></div>
    <div className="metric-value">{value}</div>
    <div className="metric-foot"><span className={positive ? "up" : "down"}>{positive ? <ArrowUpRight size={15}/> : <ArrowDownRight size={15}/>} {change}</span><span>vs last month</span></div>
  </article>;
}

export default function App() {
  const [page, setPage] = useState("Overview");
  const [mobileOpen, setMobileOpen] = useState(false);
  const [rows, setRows] = useState(initialRows);
  const [query, setQuery] = useState("");
  const [form, setForm] = useState({
    applicant_name: "", loan_amount: "", applicant_income: "", coapplicant_income: "",
    loan_term: "360", credit_history: "1", property_area: "Urban",
    gender: "Male", married: "No", education: "Graduate",
    self_employed: "No", dependents: "0"
  });
  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [chat, setChat] = useState("");
  const [messages, setMessages] = useState([
    { from: "bot", text: "Hello! I’m Fivora Assist. Connect your document Q&A endpoint to enable loan policy answers." }
  ]);

  const filteredRows = useMemo(() => rows.filter(r =>
    `${r.id} ${r.name} ${r.type} ${r.status}`.toLowerCase().includes(query.toLowerCase())
  ), [rows, query]);

  const nav = [
    { label: "WORKSPACE", items: [
      { name: "Overview", icon: LayoutDashboard },
      { name: "Applications", icon: ClipboardList },
      { name: "New application", icon: FilePlus2 }
    ]},
    { label: "INTELLIGENCE", items: [
      { name: "AI assistant", icon: BrainCircuit },
      { name: "Model insights", icon: Activity }
    ]},
    { label: "PREFERENCES", items: [{ name: "Settings", icon: Settings }] }
  ];

  function changeField(e) {
    setForm({ ...form, [e.target.name]: e.target.value });
  }

  async function submitApplication(e) {
    e.preventDefault();
    setError(""); setResult(null); setLoading(true);
    const payload = {
      applicant_name: form.applicant_name,
      loan_amount: Number(form.loan_amount),
      applicant_income: Number(form.applicant_income),
      coapplicant_income: Number(form.coapplicant_income || 0),
      loan_term: Number(form.loan_term),
      credit_history: Number(form.credit_history),
      property_area: form.property_area,
      gender: form.gender,
      married: form.married,
      education: form.education,
      self_employed: form.self_employed,
      dependents: form.dependents
    };
    try {
      if (import.meta.env.VITE_DEMO_MODE !== "false") {
        await new Promise(resolve => setTimeout(resolve, 650));
        setResult({ prediction: "Demo response", note: "Demo mode is enabled. This is not a real loan decision. Set VITE_DEMO_MODE=false and configure the exact backend endpoint to get a model response." });
      } else {
        const data = await predictLoan(payload);
        setResult({ prediction: data.prediction ?? data.result ?? data.status ?? "Response received", note: JSON.stringify(data, null, 2) });
      }
      setRows(prev => [{ id: `LN-${2026 + prev.length}`, name: form.applicant_name, type: "Loan application", amount: `₹${Number(form.loan_amount).toLocaleString("en-IN")}`, date: "Just now", status: "Pending" }, ...prev]);
    } catch (err) {
      setError(err.response?.data?.detail || err.message || "Could not connect to the backend. Check that your API is running and the endpoint is correct.");
    } finally { setLoading(false); }
  }

  function sendMessage(e) {
    e.preventDefault();
    if (!chat.trim()) return;
    setMessages(prev => [...prev, { from: "user", text: chat }, { from: "bot", text: "The frontend chat is ready. To answer using your PDF documents, connect this page to your existing RAG question-answer API." }]);
    setChat("");
  }

  function Sidebar() {
    return <aside className={`sidebar ${mobileOpen ? "show" : ""}`}>
      <div className="brand"><div className="brand-mark"><ShieldCheck size={22}/></div><div><b>fivora</b><small>LOAN INTELLIGENCE</small></div><button className="mobile-close" onClick={() => setMobileOpen(false)}><X/></button></div>
      <div className="workspace-switch"><div className="workspace-avatar">F</div><div><b>Fivora Finance</b><small>Workspace</small></div><ChevronDown size={16}/></div>
      {nav.map(group => <div className="nav-group" key={group.label}><div className="nav-label">{group.label}</div>{group.items.map(item => <button key={item.name} className={`nav-link ${page === item.name ? "active" : ""}`} onClick={() => {setPage(item.name); setMobileOpen(false);}}><item.icon size={18}/><span>{item.name}</span>{item.name === "Applications" && <em>{rows.length}</em>}</button>)}</div>)}
      <div className="sidebar-bottom"><div className="help-card"><div className="help-icon"><CircleHelp size={18}/></div><b>Need a hand?</b><p>Visit our help centre for guidance.</p><button onClick={() => setPage("AI assistant")}>Get support <ArrowUpRight size={14}/></button></div><div className="profile"><div className="profile-avatar">NC</div><div><b>Nisanth Chandran</b><small>Project administrator</small></div><ChevronDown size={16}/></div></div>
    </aside>;
  }

  return <div className="app-shell">
    <Sidebar/>
    {mobileOpen && <div className="scrim" onClick={() => setMobileOpen(false)}/>}
    <main className="main-area">
      <header className="topbar"><button className="menu-btn" onClick={() => setMobileOpen(true)}><Menu/></button><div className="breadcrumb">Workspace <span>/</span> <b>{page}</b></div><div className="top-actions"><div className="search-box"><Search size={16}/><input placeholder="Search anything..." value={query} onChange={e => setQuery(e.target.value)}/><kbd>⌘ K</kbd></div><button className="icon-btn" aria-label="Notifications"><Bell size={19}/><i/></button><div className="top-avatar">NC</div></div></header>
      <div className="content">
        {page === "Overview" && <>
          <div className="page-heading"><div><div className="eyebrow">MONDAY, DECEMBER 25, 2026</div><h1>Good morning, Nisanth <span>✦</span></h1><p>Here’s what’s happening with your loan portfolio today.</p></div><button className="primary-btn" onClick={() => setPage("New application")}><FilePlus2 size={17}/> New application</button></div>
          <div className="notice"><Sparkles size={17}/><span><b>Welcome to Fivora.</b> This dashboard currently uses sample figures until you connect your live database and APIs.</span><button onClick={() => setPage("Settings")}>Configure</button></div>
          <section className="metric-grid">
            <Metric title="Total applications" value="1,284" change="+12.8%" positive icon={ClipboardList} tone="purple"/>
            <Metric title="Approved loans" value="796" change="+8.2%" positive icon={CheckCircle2} tone="green"/>
            <Metric title="Pending review" value="308" change="+2.4%" positive icon={Clock3} tone="amber"/>
            <Metric title="Rejected loans" value="180" change="-4.6%" positive icon={XCircle} tone="red"/>
          </section>
          <section className="charts-grid">
            <article className="card chart-card"><div className="card-heading"><div><h3>Application overview</h3><p>Monthly loan applications · Sample data</p></div><button className="select-btn">Last 12 months <ChevronDown size={14}/></button></div><div className="chart-area"><ResponsiveContainer width="100%" height="100%"><AreaChart data={trend} margin={{top:12,right:8,left:-20,bottom:0}}><defs><linearGradient id="fillBlue" x1="0" y1="0" x2="0" y2="1"><stop offset="0%" stopColor="#536dfe" stopOpacity={0.22}/><stop offset="100%" stopColor="#536dfe" stopOpacity={0.01}/></linearGradient></defs><CartesianGrid stroke="#edf0f5" vertical={false}/><XAxis dataKey="month" axisLine={false} tickLine={false} tick={{fill:"#8992a5",fontSize:12}}/><YAxis axisLine={false} tickLine={false} tick={{fill:"#8992a5",fontSize:12}}/><Tooltip/><Area type="monotone" dataKey="applications" stroke="#536dfe" strokeWidth={2.5} fill="url(#fillBlue)"/></AreaChart></ResponsiveContainer></div></article>
            <article className="card chart-card distribution-card"><div className="card-heading"><div><h3>Application status</h3><p>Portfolio distribution · Sample data</p></div><button className="more-btn">•••</button></div><div className="donut-wrap"><ResponsiveContainer width="100%" height="100%"><PieChart><Pie data={distribution} dataKey="value" nameKey="name" innerRadius={65} outerRadius={88} paddingAngle={4} stroke="none">{distribution.map(d=><Cell key={d.name} fill={d.color}/>)}</Pie><Tooltip/></PieChart></ResponsiveContainer><div className="donut-label"><b>1,284</b><small>Total</small></div></div><div className="legend">{distribution.map(d=><div key={d.name}><i style={{background:d.color}}/><span>{d.name}</span><b>{d.value}%</b></div>)}</div></article>
          </section>
          <section className="card table-card"><div className="card-heading"><div><h3>Recent applications</h3><p>Keep track of the latest loan requests.</p></div><button className="text-btn" onClick={() => setPage("Applications")}>View all <ArrowUpRight size={15}/></button></div><ApplicationTable rows={filteredRows.slice(0,4)}/></section>
        </>}
        {page === "Applications" && <><div className="page-heading"><div><div className="eyebrow">LOAN MANAGEMENT</div><h1>Applications</h1><p>Review and track submitted loan applications.</p></div><button className="primary-btn" onClick={() => setPage("New application")}><FilePlus2 size={17}/> New application</button></div><section className="card table-card"><div className="card-heading"><div><h3>All applications</h3><p>{rows.length} records shown · sample and current-session entries</p></div><div className="table-search"><Search size={16}/><input placeholder="Search applications..." value={query} onChange={e=>setQuery(e.target.value)}/></div></div><ApplicationTable rows={filteredRows}/></section></>}
        {page === "New application" && <><div className="page-heading"><div><div className="eyebrow">LOAN MANAGEMENT</div><h1>New application</h1><p>Enter applicant information to request a prediction from your loan model.</p></div></div><form className="card application-form" onSubmit={submitApplication}><div className="form-section-title"><div className="section-icon"><Users size={18}/></div><div><h3>Applicant information</h3><p>Basic details about the primary applicant.</p></div></div><div className="form-grid">
          <Field label="Applicant full name" name="applicant_name" value={form.applicant_name} onChange={changeField} placeholder="e.g. Arun Kumar" required/>
          <Field label="Gender" name="gender" value={form.gender} onChange={changeField} options={["Male","Female"]}/>
          <Field label="Marital status" name="married" value={form.married} onChange={changeField} options={["No","Yes"]}/>
          <Field label="Dependents" name="dependents" value={form.dependents} onChange={changeField} options={["0","1","2","3+"]}/>
          <Field label="Education" name="education" value={form.education} onChange={changeField} options={["Graduate","Not Graduate"]}/>
          <Field label="Self employed" name="self_employed" value={form.self_employed} onChange={changeField} options={["No","Yes"]}/>
        </div><div className="form-divider"/><div className="form-section-title"><div className="section-icon blue"><Wallet size={18}/></div><div><h3>Financial details</h3><p>Income and requested loan information. Amounts are in INR.</p></div></div><div className="form-grid">
          <Field label="Applicant monthly income (₹)" name="applicant_income" type="number" value={form.applicant_income} onChange={changeField} placeholder="e.g. 50000" required/>
          <Field label="Co-applicant monthly income (₹)" name="coapplicant_income" type="number" value={form.coapplicant_income} onChange={changeField} placeholder="e.g. 20000"/>
          <Field label="Requested loan amount (₹)" name="loan_amount" type="number" value={form.loan_amount} onChange={changeField} placeholder="e.g. 1500000" required/>
          <Field label="Loan term (months)" name="loan_term" type="number" value={form.loan_term} onChange={changeField} required/>
          <Field label="Credit history" name="credit_history" value={form.credit_history} onChange={changeField} options={[{value:"1",label:"Good (1)"},{value:"0",label:"Poor (0)"}]}/>
          <Field label="Property area" name="property_area" value={form.property_area} onChange={changeField} options={["Urban","Semiurban","Rural"]}/>
        </div>{error && <div className="error-box">{error}</div>}{result && <div className="result-box"><div className="result-title"><CheckCircle2 size={19}/> Backend response</div><b>{result.prediction}</b><p>{result.note}</p></div>}<div className="form-actions"><span><ShieldCheck size={15}/> Your information is used for this project demonstration.</span><button className="primary-btn" disabled={loading}>{loading ? "Submitting..." : "Submit application"} <ArrowUpRight size={16}/></button></div></form></>}
        {page === "AI assistant" && <><div className="page-heading"><div><div className="eyebrow">FIVORA INTELLIGENCE</div><h1>AI loan assistant</h1><p>Ask questions about your loan policy documents and project knowledge base.</p></div></div><div className="card chat-card"><div className="chat-head"><div className="chat-logo"><BrainCircuit/></div><div><b>Fivora Assist</b><small><i/> Assistant interface · RAG connection pending</small></div></div><div className="chat-messages">{messages.map((m,i)=><div className={`chat-message ${m.from}`} key={i}><div className="chat-bubble">{m.text}</div></div>)}</div><form className="chat-input" onSubmit={sendMessage}><input value={chat} onChange={e=>setChat(e.target.value)} placeholder="Ask about loan eligibility, documents, or policies..."/><button className="primary-btn" aria-label="Send message"><Send size={17}/></button></form></div></>}
        {page === "Model insights" && <><div className="page-heading"><div><div className="eyebrow">FIVORA INTELLIGENCE</div><h1>Model insights</h1><p>Monitor your machine-learning model and prediction workflow.</p></div></div><div className="metric-grid"><Metric title="Model status" value="Not connected" change="API setup required" positive={false} icon={BrainCircuit} tone="purple"/><Metric title="Predictions today" value="—" change="Connect backend" positive icon={TrendingUp} tone="green"/><Metric title="Model accuracy" value="—" change="Load evaluation metrics" positive icon={Activity} tone="amber"/><Metric title="Last trained" value="—" change="Not available" positive={false} icon={Clock3} tone="red"/></div><div className="card setup-card"><Sparkles/><div><h3>Connect your trained model</h3><p>Once your backend prediction and model-metrics endpoints are connected, this page can display real performance information. Do not treat sample dashboard values as model metrics.</p></div></div></>}
        {page === "Settings" && <><div className="page-heading"><div><div className="eyebrow">PREFERENCES</div><h1>Project settings</h1><p>Configuration information for connecting your frontend.</p></div></div><div className="card settings-card"><h3>Backend connection</h3><p>Set your API address in the frontend <code>.env</code> file.</p><div className="setting-row"><span>API base URL</span><code>{import.meta.env.VITE_API_BASE_URL || "http://127.0.0.1:8000"}</code></div><div className="setting-row"><span>Prediction endpoint</span><code>{import.meta.env.VITE_PREDICT_ENDPOINT || "/predict"}</code></div><div className="setting-row"><span>Demo mode</span><Status value={import.meta.env.VITE_DEMO_MODE === "false" ? "Connected" : "Pending"}/></div><p className="settings-note">Before switching demo mode off, confirm your backend route, HTTP method, request schema, and response format.</p></div></>}
      </div>
      <footer className="footer"><span>© 2026 Fivora Finance. Built for loan intelligence.</span><span><span className="online-dot"/> System interface ready</span></footer>
    </main>
  </div>;
}

function Field({label,name,value,onChange,placeholder,type="text",options,required}) {
  return <label className="field"><span>{label}{required && <b> *</b>}</span>{options ? <select name={name} value={value} onChange={onChange}>{options.map(o=>{const v=typeof o==="string"?o:o.value;const l=typeof o==="string"?o:o.label;return <option value={v} key={v}>{l}</option>})}</select> : <input name={name} type={type} value={value} onChange={onChange} placeholder={placeholder} required={required} min={type==="number"?"0":undefined}/>}</label>;
}
function ApplicationTable({rows}) {
  return <div className="table-wrap"><table><thead><tr><th>APPLICATION ID</th><th>APPLICANT</th><th>LOAN TYPE</th><th>AMOUNT</th><th>SUBMITTED</th><th>STATUS</th></tr></thead><tbody>{rows.length ? rows.map(r=><tr key={r.id}><td className="id-cell">{r.id}</td><td><b>{r.name}</b></td><td>{r.type}</td><td className="amount-cell">{r.amount}</td><td>{r.date}</td><td><Status value={r.status}/></td></tr>) : <tr><td colSpan="6" className="empty">No matching applications found.</td></tr>}</tbody></table></div>;
}