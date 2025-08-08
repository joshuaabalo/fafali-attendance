import React, { useEffect, useState } from "react";

// Fafali Attendance Tracker - Single-file React prototype
// - Uses localStorage for persistence (offline capable)
// - Tailwind classes for styling (no imports required here in code preview)
// - Primary color: #0e783d
// - Roles: Admin (admin123) / Staff (staff123) for demo

export default function FafaliAttendanceApp() {
  const STORAGE_KIDS = "fafali_kids_v1";
  const STORAGE_ATT = "fafali_attendance_v1";
  const STORAGE_USER = "fafali_user_v1";

  // Sample data
  const sampleKids = [
    {
      id: 1,
      name: "Akosua Mensah",
      age: 10,
      gender: "Female",
      guardianName: "Mary Mensah",
      guardianContact: "0244000000",
      program: "STEM",
      photo: "",
    },
    {
      id: 2,
      name: "Kofi Owusu",
      age: 12,
      gender: "Male",
      guardianName: "Samuel Owusu",
      guardianContact: "0244111111",
      program: "Library",
      photo: "",
    },
  ];

  const [kids, setKids] = useState([]);
  const [attendance, setAttendance] = useState([]);
  const [user, setUser] = useState(null); // {role: 'admin'|'staff', name}
  const [screen, setScreen] = useState("home");

  // UI states
  const [todayDate, setTodayDate] = useState(() => new Date().toISOString().slice(0, 10));
  const [search, setSearch] = useState("");
  const [form, setForm] = useState({ name: "", age: "", gender: "Female", guardianName: "", guardianContact: "", program: "STEM", photo: "" });
  const [editingId, setEditingId] = useState(null);

  // Reports filters
  const [reportFrom, setReportFrom] = useState("");
  const [reportTo, setReportTo] = useState("");
  const [reportProgram, setReportProgram] = useState("");

  useEffect(() => {
    const k = JSON.parse(localStorage.getItem(STORAGE_KIDS) || "null");
    const a = JSON.parse(localStorage.getItem(STORAGE_ATT) || "null");
    const u = JSON.parse(localStorage.getItem(STORAGE_USER) || "null");
    if (k && Array.isArray(k)) setKids(k);
    else {
      setKids(sampleKids);
      localStorage.setItem(STORAGE_KIDS, JSON.stringify(sampleKids));
    }
    if (a && Array.isArray(a)) setAttendance(a);
    else localStorage.setItem(STORAGE_ATT, JSON.stringify([]));
    if (u) setUser(u);
  }, []);

  useEffect(() => {
    localStorage.setItem(STORAGE_KIDS, JSON.stringify(kids));
  }, [kids]);

  useEffect(() => {
    localStorage.setItem(STORAGE_ATT, JSON.stringify(attendance));
  }, [attendance]);

  useEffect(() => {
    localStorage.setItem(STORAGE_USER, JSON.stringify(user));
  }, [user]);

  // Helpers
  function nextId(list) {
    return list.length ? Math.max(...list.map((i) => i.id)) + 1 : 1;
  }

  // Auth (simple demo)
  function login(role, pin) {
    if ((role === "admin" && pin === "admin123") || (role === "staff" && pin === "staff123")) {
      setUser({ role, name: role === "admin" ? "Admin" : "Staff" });
      setScreen("home");
      return true;
    }
    return false;
  }

  function logout() {
    setUser(null);
    setScreen("login");
  }

  // Kid CRUD
  function addKid(e) {
    e.preventDefault();
    const newKid = { ...form, id: nextId(kids), age: Number(form.age) };
    const updated = [...kids, newKid];
    setKids(updated);
    setForm({ name: "", age: "", gender: "Female", guardianName: "", guardianContact: "", program: "STEM", photo: "" });
    setEditingId(null);
    setScreen("manage");
  }

  function startEdit(kid) {
    setForm({ name: kid.name, age: kid.age, gender: kid.gender, guardianName: kid.guardianName, guardianContact: kid.guardianContact, program: kid.program, photo: kid.photo });
    setEditingId(kid.id);
    setScreen("manage");
  }

  function saveEdit(e) {
    e.preventDefault();
    setKids(kids.map((k) => (k.id === editingId ? { ...k, ...form, age: Number(form.age) } : k)));
    setForm({ name: "", age: "", gender: "Female", guardianName: "", guardianContact: "", program: "STEM", photo: "" });
    setEditingId(null);
    setScreen("manage");
  }

  function removeKid(id) {
    if (!confirm("Delete this child?")) return;
    setKids(kids.filter((k) => k.id !== id));
    // remove attendance records for that kid
    setAttendance(attendance.filter((a) => a.kidId !== id));
  }

  // Attendance
  function markPresent(kidId, date, status) {
    const existingIndex = attendance.findIndex((a) => a.kidId === kidId && a.date === date);
    if (existingIndex >= 0) {
      const copy = [...attendance];
      copy[existingIndex].status = status;
      setAttendance(copy);
    } else {
      setAttendance([...attendance, { id: nextId(attendance), kidId, date, status }]);
    }
  }

  function getStatus(kidId, date) {
    const rec = attendance.find((a) => a.kidId === kidId && a.date === date);
    return rec ? rec.status : "Absent";
  }

  function saveAttendanceForDate(date) {
    alert("Attendance saved for " + date);
    setScreen("home");
  }

  // Reports
  function filteredAttendance() {
    let from = reportFrom || "1900-01-01";
    let to = reportTo || "9999-12-31";
    return attendance.filter((a) => a.date >= from && a.date <= to && (reportProgram ? kids.find((k) => k.id === a.kidId)?.program === reportProgram : true));
  }

  function exportCSV(data, filename = "export.csv") {
    if (!data.length) {
      alert("No data to export");
      return;
    }
    const keys = Object.keys(data[0]);
    const csv = [keys.join(","), ...data.map((row) => keys.map((k) => `"${String(row[k] ?? "").replace(/"/g, '""')}"`).join(","))].join("\n");
    const blob = new Blob([csv], { type: "text/csv;charset=utf-8;" });
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = filename;
    a.click();
    URL.revokeObjectURL(url);
  }

  function exportAttendanceCSV() {
    const rows = attendance.map((a) => ({
      Date: a.date,
      KidID: a.kidId,
      KidName: kids.find((k) => k.id === a.kidId)?.name || "",
      Status: a.status,
      Program: kids.find((k) => k.id === a.kidId)?.program || "",
    }));
    exportCSV(rows, "fafali_attendance.csv");
  }

  function exportKidsCSV() {
    exportCSV(kids.map((k) => ({ ID: k.id, Name: k.name, Age: k.age, Gender: k.gender, GuardianName: k.guardianName, GuardianContact: k.guardianContact, Program: k.program })), "fafali_kids.csv");
  }

  // UI Components
  function Header() {
    return (
      <div className="flex items-center justify-between px-4 py-3 bg-white shadow-sm">
        <div className="flex items-center gap-3">
          <div style={{ width: 48, height: 48, borderRadius: 8, background: "#0e783d" }} className="flex items-center justify-center text-white font-bold">F</div>
          <div>
            <div className="font-bold">FAFALI</div>
            <div className="text-xs text-gray-500">Attendance Tracker</div>
          </div>
        </div>
        <div className="flex items-center gap-3">
          {user && <div className="text-sm text-gray-700">{user.name} ({user.role})</div>}
          {user ? (
            <button onClick={logout} className="px-3 py-1 border rounded text-sm">Logout</button>
          ) : null}
        </div>
      </div>
    );
  }

  function LoginScreen() {
    const [role, setRole] = useState("staff");
    const [pin, setPin] = useState("");
    const [err, setErr] = useState("");
    return (
      <div className="p-4 max-w-xl mx-auto">
        <div className="bg-white p-6 rounded shadow">
          <h2 className="text-xl font-semibold mb-2">Sign in to Fafali</h2>
          <p className="text-sm text-gray-600 mb-4">Choose role then enter demo PIN. Admin: admin123, Staff: staff123</p>
          <div className="mb-3">
            <label className="block text-sm">Role</label>
            <select value={role} onChange={(e) => setRole(e.target.value)} className="w-full border p-2 rounded">
              <option value="staff">Staff</option>
              <option value="admin">Admin</option>
            </select>
          </div>
          <div className="mb-3">
            <label className="block text-sm">PIN</label>
            <input value={pin} onChange={(e) => setPin(e.target.value)} className="w-full border p-2 rounded" />
          </div>
          {err && <div className="text-red-600 mb-2">{err}</div>}
          <div className="flex gap-2">
            <button className="flex-1 bg-[#0e783d] text-white px-4 py-2 rounded" onClick={() => { if (!login(role, pin)) setErr("Invalid PIN"); }}>
              Sign in
            </button>
            <button className="px-4 py-2 border rounded" onClick={() => { setKids(sampleKids); setAttendance([]); setScreen("home"); setUser({ role: "admin", name: "Demo" }); }}>
              Demo
            </button>
          </div>
        </div>
      </div>
    );
  }

  function HomeScreen() {
    const presentCount = kids.filter((k) => getStatus(k.id, todayDate) === "Present").length;
    return (
      <div className="p-4">
        <div className="grid grid-cols-1 sm:grid-cols-3 gap-3 mb-4">
          <div className="p-4 bg-white rounded shadow">
            <div className="text-sm text-gray-500">Total enrolled</div>
            <div className="text-2xl font-semibold">{kids.length}</div>
          </div>
          <div className="p-4 bg-white rounded shadow">
            <div className="text-sm text-gray-500">Present today ({todayDate})</div>
            <div className="text-2xl font-semibold text-[#0e783d]">{presentCount}</div>
          </div>
          <div className="p-4 bg-white rounded shadow">
            <div className="text-sm text-gray-500">Quick actions</div>
            <div className="mt-2 flex flex-col gap-2">
              <button onClick={() => setScreen("take")} className="w-full bg-[#0e783d] text-white py-2 rounded">Take Attendance</button>
              <button onClick={() => setScreen("reports")} className="w-full border py-2 rounded">View Reports</button>
              {user?.role === "admin" && (<button onClick={() => setScreen("manage")} className="w-full border py-2 rounded">Manage Kids</button>)}
            </div>
          </div>
        </div>

        <div className="bg-white p-4 rounded shadow">
          <h3 className="font-semibold mb-2">Today's Snapshot</h3>
          <div className="overflow-x-auto">
            <table className="w-full text-left">
              <thead className="text-sm text-gray-600">
                <tr>
                  <th className="py-2">Name</th>
                  <th className="py-2">Program</th>
                  <th className="py-2">Status</th>
                </tr>
              </thead>
              <tbody>
                {kids.filter(k => k.name.toLowerCase().includes(search.toLowerCase())).map((k) => (
                  <tr key={k.id} className="border-t">
                    <td className="py-2">{k.name}</td>
                    <td className="py-2 text-sm text-gray-600">{k.program}</td>
                    <td className="py-2">{getStatus(k.id, todayDate)}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      </div>
    );
  }

  function TakeAttendance() {
    return (
      <div className="p-4">
        <div className="bg-white p-4 rounded shadow">
          <div className="flex items-center gap-3 mb-3">
            <label className="text-sm">Date</label>
            <input value={todayDate} onChange={(e) => setTodayDate(e.target.value)} type="date" className="border p-2 rounded" />
            <input placeholder="Search" value={search} onChange={(e) => setSearch(e.target.value)} className="border p-2 rounded flex-1" />
          </div>

          <div className="space-y-2 max-h-[50vh] overflow-y-auto">
            {kids.filter(k => k.name.toLowerCase().includes(search.toLowerCase())).map((k) => (
              <div key={k.id} className="flex items-center justify-between p-2 border rounded">
                <div className="flex items-center gap-3">
                  <div className="w-10 h-10 rounded-full bg-gray-200 flex items-center justify-center">{k.name.split(" ")[0].slice(0,1)}</div>
                  <div>
                    <div className="font-medium">{k.name}</div>
                    <div className="text-xs text-gray-500">{k.program} • Age {k.age}</div>
                  </div>
                </div>
                <div className="flex items-center gap-2">
                  <button onClick={() => markPresent(k.id, todayDate, "Present")} className={`px-3 py-1 rounded ${getStatus(k.id, todayDate) === "Present" ? "bg-[#0e783d] text-white" : "border"}`}>Present</button>
                  <button onClick={() => markPresent(k.id, todayDate, "Absent")} className={`px-3 py-1 rounded ${getStatus(k.id, todayDate) === "Absent" ? "bg-red-500 text-white" : "border"}`}>Absent</button>
                </div>
              </div>
            ))}
          </div>

          <div className="mt-3 flex gap-2">
            <button onClick={() => { saveAttendanceForDate(todayDate); }} className="bg-[#0e783d] text-white px-4 py-2 rounded">Save Attendance</button>
            <button onClick={() => { setScreen("home"); }} className="px-4 py-2 border rounded">Cancel</button>
          </div>
        </div>
      </div>
    );
  }

  function ManageKids() {
    return (
      <div className="p-4">
        <div className="flex items-center justify-between mb-3">
          <h3 className="font-semibold">Manage Kids</h3>
          <div className="flex gap-2">
            <button onClick={exportKidsCSV} className="px-3 py-1 border rounded">Export CSV</button>
            <button onClick={() => { setForm({ name: "", age: "", gender: "Female", guardianName: "", guardianContact: "", program: "STEM", photo: "" }); setEditingId(null); setScreen("manage"); }} className="px-3 py-1 bg-[#0e783d] text-white rounded">Add Kid</button>
          </div>
        </div>

        <div className="bg-white p-3 rounded shadow">
          <div className="overflow-x-auto">
            <table className="w-full text-left text-sm">
              <thead className="text-gray-600">
                <tr>
                  <th className="py-2">Name</th>
                  <th className="py-2">Age</th>
                  <th className="py-2">Program</th>
                  <th className="py-2">Guardian</th>
                  <th className="py-2">Actions</th>
                </tr>
              </thead>
              <tbody>
                {kids.map((k) => (
                  <tr key={k.id} className="border-t">
                    <td className="py-2">{k.name}</td>
                    <td className="py-2">{k.age}</td>
                    <td className="py-2">{k.program}</td>
                    <td className="py-2 text-sm text-gray-600">{k.guardianName} • {k.guardianContact}</td>
                    <td className="py-2">
                      <div className="flex gap-2">
                        <button onClick={() => startEdit(k)} className="px-2 py-1 border rounded text-sm">Edit</button>
                        <button onClick={() => removeKid(k.id)} className="px-2 py-1 border rounded text-sm">Delete</button>
                      </div>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>

          <div className="mt-4">
            <form onSubmit={editingId ? saveEdit : addKid} className="space-y-2">
              <div className="grid grid-cols-1 sm:grid-cols-3 gap-2">
                <input placeholder="Full name" value={form.name} onChange={(e) => setForm({ ...form, name: e.target.value })} className="border p-2 rounded" required />
                <input placeholder="Age" type="number" value={form.age} onChange={(e) => setForm({ ...form, age: e.target.value })} className="border p-2 rounded" required />
                <select value={form.gender} onChange={(e) => setForm({ ...form, gender: e.target.value })} className="border p-2 rounded">
                  <option>Female</option>
                  <option>Male</option>
                  <option>Other</option>
                </select>
              </div>
              <div className="grid grid-cols-1 sm:grid-cols-2 gap-2">
                <input placeholder="Guardian name" value={form.guardianName} onChange={(e) => setForm({ ...form, guardianName: e.target.value })} className="border p-2 rounded" required />
                <input placeholder="Guardian contact" value={form.guardianContact} onChange={(e) => setForm({ ...form, guardianContact: e.target.value })} className="border p-2 rounded" required />
              </div>
              <div className="grid grid-cols-1 sm:grid-cols-2 gap-2">
                <select value={form.program} onChange={(e) => setForm({ ...form, program: e.target.value })} className="border p-2 rounded">
                  <option>STEM</option>
                  <option>Sports</option>
                  <option>Library</option>
                  <option>Other</option>
                </select>
                <input placeholder="Photo URL (optional)" value={form.photo} onChange={(e) => setForm({ ...form, photo: e.target.value })} className="border p-2 rounded" />
              </div>
              <div className="flex gap-2">
                <button type="submit" className="px-4 py-2 bg-[#0e783d] text-white rounded">{editingId ? "Save" : "Add"}</button>
                <button type="button" onClick={() => { setForm({ name: "", age: "", gender: "Female", guardianName: "", guardianContact: "", program: "STEM", photo: "" }); setEditingId(null); }} className="px-4 py-2 border rounded">Reset</button>
              </div>
            </form>
          </div>
        </div>
      </div>
    );
  }

  function Reports() {
    const data = filteredAttendance();
    const summaryByKid = kids.map((k) => ({
      id: k.id,
      name: k.name,
      program: k.program,
      attended: data.filter((d) => d.kidId === k.id && d.status === "Present").length,
      total: data.filter((d) => d.kidId === k.id).length,
    }));

    return (
      <div className="p-4">
        <div className="bg-white p-4 rounded shadow">
          <div className="grid grid-cols-1 sm:grid-cols-4 gap-2 mb-3">
            <input type="date" value={reportFrom} onChange={(e) => setReportFrom(e.target.value)} className="border p-2 rounded" />
            <input type="date" value={reportTo} onChange={(e) => setReportTo(e.target.value)} className="border p-2 rounded" />
            <select value={reportProgram} onChange={(e) => setReportProgram(e.target.value)} className="border p-2 rounded">
              <option value="">All programs</option>
              {[...new Set(kids.map(k => k.program))].map(p => <option key={p} value={p}>{p}</option>)}
            </select>
            <div className="flex gap-2">
              <button onClick={exportAttendanceCSV} className="px-3 py-2 bg-[#0e783d] text-white rounded">Export Attendance CSV</button>
              <button onClick={() => { setReportFrom(""); setReportTo(""); setReportProgram(""); }} className="px-3 py-2 border rounded">Reset</button>
            </div>
          </div>

          <div className="overflow-x-auto">
            <table className="w-full text-left text-sm">
              <thead className="text-gray-600">
                <tr>
                  <th className="py-2">Name</th>
                  <th className="py-2">Program</th>
                  <th className="py-2">Days Present</th>
                  <th className="py-2">Total Records</th>
                </tr>
              </thead>
              <tbody>
                {summaryByKid.map(s => (
                  <tr key={s.id} className="border-t">
                    <td className="py-2">{s.name}</td>
                    <td className="py-2">{s.program}</td>
                    <td className="py-2">{s.attended}</td>
                    <td className="py-2">{s.total}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      </div>
    );
  }

  // Main render
  return (
    <div className="min-h-screen bg-gray-50">
      <Header />
      <div className="max-w-5xl mx-auto py-6">
        {!user && <LoginScreen />}
        {user && screen === "home" && <HomeScreen />}
        {user && screen === "take" && <TakeAttendance />}
        {user && screen === "manage" && user.role === "admin" && <ManageKids />}
        {user && screen === "reports" && <Reports />}
      </div>

      <div className="fixed bottom-4 right-4 flex flex-col gap-2">
        <button onClick={() => setScreen("home")} className="px-3 py-2 bg-white border rounded">Home</button>
        <button onClick={() => setScreen("take")} className="px-3 py-2 bg-white border rounded">Take Attendance</button>
        {user?.role === "admin" && <button onClick={() => setScreen("manage")} className="px-3 py-2 bg-white border rounded">Manage Kids</button>}
        <button onClick={() => setScreen("reports")} className="px-3 py-2 bg-white border rounded">Reports</button>
      </div>
    </div>
  );
}
