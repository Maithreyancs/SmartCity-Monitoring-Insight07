import React, { useEffect, useState } from 'react';
import {
  BarChart3,
  Brain,
  Car,
  MapPin,
  MessageSquare,
  Mic,
  Send,
  ShieldAlert,
  Zap,
} from 'lucide-react';
import {
  BarChart,
  Bar,
  LineChart,
  Line,
  PieChart,
  Pie,
  Cell,
  Legend,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  ResponsiveContainer,
} from 'recharts';
import { api } from './services/api';

type PageId =
  | 'overview'
  | 'traffic'
  | 'utilities'
  | 'safety'
  | 'map'
  | 'predictions'
  | 'chatbot';

const NAV_ITEMS: { id: PageId; label: string; icon: React.ReactNode }[] = [
  { id: 'overview', label: 'Dashboard', icon: <BarChart3 className="w-4 h-4" /> },
  { id: 'traffic', label: 'Traffic Intelligence', icon: <Car className="w-4 h-4" /> },
  { id: 'utilities', label: 'Utilities Intelligence', icon: <Zap className="w-4 h-4" /> },
  { id: 'safety', label: 'Public Safety', icon: <ShieldAlert className="w-4 h-4" /> },
  { id: 'map', label: 'Overview', icon: <MapPin className="w-4 h-4" /> },
  { id: 'predictions', label: 'AI Predictions', icon: <Brain className="w-4 h-4" /> },
  { id: 'chatbot', label: 'Chatbot', icon: <MessageSquare className="w-4 h-4" /> },
];

export default function App() {
  const [page, setPage] = useState<PageId>('overview');
  const [predictionDept, setPredictionDept] = useState<'Traffic Intelligence' | 'Utilities Intelligence'>('Traffic Intelligence');
  const [overview, setOverview] = useState<any>(null);
  const [traffic, setTraffic] = useState<any[]>([]);
  const [utilities, setUtilities] = useState<any[]>([]);
  const [safety, setSafety] = useState<any[]>([]);
  const [predictions, setPredictions] = useState<any>(null);
  const [mapFilter, setMapFilter] = useState<'ALL' | 'TRAFFIC' | 'UTILITIES' | 'SAFETY'>('ALL');
  const [error, setError] = useState<string | null>(null);

  const loadData = async () => {
    try {
      const [ov, tr, ut, sf] = await Promise.all([
        api.getOverview(),
        api.getTraffic(),
        api.getUtilities(),
        api.getSafety(),
      ]);
      setOverview(ov);
      setTraffic(tr);
      setUtilities(ut);
      setSafety(sf);
      setError(null);
    } catch (e: any) {
      setError(e.message || 'Backend connection error');
    }
  };

  useEffect(() => {
    loadData();
    const timer = setInterval(loadData, 10000); // 10s backend-aligned refresh
    return () => clearInterval(timer);
  }, []);

  useEffect(() => {
    if (page === 'predictions') api.getPredictions().then(setPredictions).catch(() => {});
  }, [page]);

  return (
    <div className="min-h-screen flex bg-transparent text-slate-900">
      <aside className="w-64 bg-navy-900 text-slate-200 flex flex-col shrink-0">
        <div className="p-5 border-b border-slate-800">
          <h1 className="font-bold text-white text-sm">Smart-City-Monitoring</h1>
        </div>
        <nav className="flex-1 p-3 space-y-1">
          {NAV_ITEMS.map((item) => (
            <button
              key={item.id}
              onClick={() => setPage(item.id)}
              className={`w-full flex items-center gap-3 px-3 py-2.5 rounded-lg text-sm font-medium transition ${
                page === item.id
                  ? 'bg-sky-500/20 text-sky-400 border border-sky-500/30'
                  : 'text-slate-300 hover:bg-navy-800 hover:text-white'
              }`}
            >
              {item.icon}
              <span>{item.label}</span>
            </button>
          ))}
        </nav>
        <div className="p-4 border-t border-slate-800 text-xs text-slate-400">
          <div className="text-emerald-400 font-medium">Backend Connected</div>
          {overview?.latest_job && (
            <div className="mt-1 truncate">
              Last Sync: {new Date(overview.latest_job.last_run_at).toLocaleTimeString()}
            </div>
          )}
        </div>
      </aside>

      <div className="flex-1 flex flex-col min-w-0">
        <header className="h-14 bg-white/75 backdrop-blur-md border-b border-slate-200/70 px-6 flex items-center justify-between sticky top-0 z-10">
          <div className="text-sm font-semibold text-slate-700">
            Urban Intelligence Platform
          </div>
          <div className="text-xs text-slate-500">
            Traffic: {traffic.length} | Utilities: {utilities.length} | Safety: {safety.length}
          </div>
        </header>

        <main className="flex-1 p-6 overflow-y-auto space-y-6">
          {error && (
            <div className="p-3 bg-red-50 border border-red-200 text-red-700 rounded-lg text-sm">
              {error}
            </div>
          )}

          {page === 'overview' && overview && (
            <div className="space-y-6">
              <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
                <Card
                  title="Traffic Intelligence"
                  value={`${overview.traffic.total_locations} Roads`}
                  sub={`Total Vehicles: ${overview.traffic.total_vehicles} | Avg Speed: ${overview.traffic.avg_speed_kmh} km/h`}
                  color="border-l-sky-500"
                />
                <Card
                  title="Utilities Intelligence"
                  value={`${overview.utilities.total_locations} Meters`}
                  sub={`15-Min Total: ${overview.utilities.total_interval_kwh} kWh (H:${overview.utilities.high_count} N:${overview.utilities.normal_count} L:${overview.utilities.low_count})`}
                  color="border-l-amber-500"
                />
                <Card
                  title="Public Safety"
                  value={`${overview.public_safety.total_incidents} Incidents`}
                  sub={`High Severity: ${overview.public_safety.high_severity_count}`}
                  color="border-l-red-500"
                />
              </div>

              <div className="bg-white p-5 rounded-xl border border-slate-200">
                <h3 className="font-semibold text-slate-800">Traffic Live Analytics</h3>
                <p className="text-xs text-slate-500 mb-4">Vehicle Count Across Monitored Roads</p>
                <div className="h-64">
                  <ResponsiveContainer width="100%" height="100%">
                    <BarChart data={traffic}>
                      <CartesianGrid strokeDasharray="3 3" />
                      <XAxis dataKey="local_body" tick={{ fontSize: 10 }} />
                      <YAxis
                        tick={{ fontSize: 10 }}
                        width={70}
                        label={{ value: 'Vehicle Count (Vehicles)', angle: -90, position: 'insideLeft', style: { fontSize: 11, fill: '#475569' } }}
                      />
                      <Tooltip />
                      <Bar dataKey="vehicle_count" fill="#0ea5e9" radius={[4, 4, 0, 0]} isAnimationActive={true} animationBegin={0} animationDuration={900} animationEasing="ease-out" />
                    </BarChart>
                  </ResponsiveContainer>
                </div>
              </div>

              <div className="bg-white p-5 rounded-xl border border-slate-200">
                <h3 className="font-semibold text-slate-800">Utilities Analytics</h3>
                <p className="text-xs text-slate-500 mb-4">Previous kW vs Current kW Across Monitored Local Bodies</p>
                <div className="h-64">
                  {utilities.length > 0 ? (
                    <ResponsiveContainer width="100%" height="100%">
                      <BarChart data={utilities}>
                        <CartesianGrid strokeDasharray="3 3" />
                        <XAxis dataKey="local_body" tick={{ fontSize: 10 }} />
                        <YAxis
                          domain={['auto', 'auto']}
                          tick={{ fontSize: 10 }}
                          width={80}
                          label={{ value: 'Power (kW)', angle: -90, position: 'insideLeft', style: { fontSize: 11, fill: '#475569' } }}
                        />
                        <Tooltip
                          formatter={(val: any, name: any, props: any) => {
                            if (name === 'Current kW' && props?.payload) {
                              const diff = (props.payload.current_reading_kwh - props.payload.previous_reading_kwh).toFixed(1);
                              return [`${val} kW (Diff: ${diff} kW)`, name];
                            }
                            return [`${val} kW`, name];
                          }}
                        />
                        <Legend />
                        <Bar dataKey="previous_reading_kwh" name="Previous kW" fill="#94a3b8" radius={[4, 4, 0, 0]} isAnimationActive={true} animationBegin={0} animationDuration={900} animationEasing="ease-out" />
                        <Bar dataKey="current_reading_kwh" name="Current kW" fill="#f59e0b" radius={[4, 4, 0, 0]} isAnimationActive={true} animationBegin={0} animationDuration={900} animationEasing="ease-out" />
                      </BarChart>
                    </ResponsiveContainer>
                  ) : (
                    <div className="h-full flex items-center justify-center text-sm text-slate-400">No utilities data available.</div>
                  )}
                </div>
              </div>

              <div className="bg-white p-5 rounded-xl border border-slate-200">
                <h3 className="font-semibold text-slate-800">Public Safety Analytics</h3>
                <p className="text-xs text-slate-500 mb-4">Distribution of Reported Incidents by Category</p>
                <div className="h-64">
                  {safety.length > 0 ? (
                    <ResponsiveContainer width="100%" height="100%">
                      <PieChart>
                        <Pie
                          data={Object.entries(
                            safety.reduce((acc: Record<string, number>, s) => {
                              acc[s.incident_category] = (acc[s.incident_category] || 0) + 1;
                              return acc;
                            }, {}),
                          ).map(([name, value]) => ({ name, value }))}
                          dataKey="value"
                          nameKey="name"
                          cx="50%"
                          cy="50%"
                          innerRadius={55}
                          outerRadius={85}
                          paddingAngle={3}
                          startAngle={90}
                          endAngle={-270}
                          isAnimationActive={true}
                          animationBegin={0}
                          animationDuration={1000}
                          animationEasing="ease-out"
                        >
                          {['#ef4444', '#f59e0b', '#0ea5e9', '#8b5cf6', '#10b981'].map((color, idx) => (
                            <Cell key={idx} fill={color} />
                          ))}
                        </Pie>
                        <Tooltip
                          formatter={(val: any, name: any, props: any) => {
                            if (name === 'Current kW' && props?.payload) {
                              const diff = (props.payload.current_reading_kwh - props.payload.previous_reading_kwh).toFixed(1);
                              return [`${val} kW (Diff: ${diff} kW)`, name];
                            }
                            return [`${val} kW`, name];
                          }}
                        />
                        <Legend />
                      </PieChart>
                    </ResponsiveContainer>
                  ) : (
                    <div className="h-full flex items-center justify-center text-sm text-slate-400">No public safety incidents reported.</div>
                  )}
                </div>
              </div>
            </div>
          )}

          {page === 'traffic' && (
            <div className="space-y-3">
              <div className="flex items-center justify-between">
                <h2 className="text-xl font-bold">Traffic Intelligence ({traffic.length} Locations)</h2>
              </div>
              <Table
                headers={['ID', 'Local Body', 'Type', 'Area', 'Road', 'Vehicles', 'Speed (km/h)', 'Density %', 'Congestion']}
                rows={traffic.map((r) => [
                  r.traffic_id,
                  r.local_body,
                  r.local_body_type,
                  r.local_area,
                  r.road_name,
                  r.vehicle_count,
                  r.avg_speed_kmh,
                  r.traffic_density,
                  r.congestion_level,
                ])}
              />
              <TrafficReportForm
                onSuccess={loadData}
                onNavigatePrediction={() => {
                  setPredictionDept('Traffic Intelligence');
                  setPage('predictions');
                }}
              />
            </div>
          )}

          {page === 'utilities' && (
            <div className="space-y-3">
              <div className="flex items-center justify-between">
                <h2 className="text-xl font-bold">Utilities Intelligence ({utilities.length} Smart Meters)</h2>
              </div>
              <Table
                headers={['ID', 'Local Body', 'Area', 'Monitoring Location', 'Meter ID', 'Prev (kWh)', 'Curr (kWh)', 'Diff (kWh)', 'Level']}
                rows={utilities.map((u) => [
                  u.utility_id,
                  u.local_body,
                  u.local_area,
                  u.monitoring_location,
                  u.meter_id,
                  u.previous_reading_kwh,
                  u.current_reading_kwh,
                  u.consumption_diff_kwh,
                  u.consumption_level,
                ])}
              />
              <UtilitiesReportForm
                onSuccess={loadData}
                onNavigatePrediction={() => {
                  setPredictionDept('Utilities Intelligence');
                  setPage('predictions');
                }}
              />
            </div>
          )}

          {page === 'safety' && (
            <div className="space-y-4">
              <div className="flex items-center justify-between">
                <h2 className="text-xl font-bold">Public Safety Intelligence ({safety.length} Incidents)</h2>
              </div>
              <Table
                headers={['ID', 'Local Body', 'Area', 'Incident Location', 'Road / Landmark', 'Category', 'Severity']}
                rows={safety.map((s) => [
                  s.incident_id,
                  s.local_body,
                  s.local_area,
                  s.incident_location,
                  s.road_or_landmark,
                  s.incident_category,
                  s.severity,
                ])}
              />
              <SafetyReportForm onSuccess={loadData} />
            </div>
          )}

          {page === 'map' && (
            <div className="space-y-6">
              <div className="flex items-center justify-between">
                <h2 className="text-xl font-bold">Overview</h2>
                <div className="flex gap-2">
                  {(['ALL', 'TRAFFIC', 'UTILITIES', 'SAFETY'] as const).map((f) => (
                    <button
                      key={f}
                      onClick={() => setMapFilter(f)}
                      className={`px-3 py-1 text-xs font-semibold rounded-lg ${
                        mapFilter === f ? 'bg-sky-600 text-white' : 'bg-white border border-slate-200 text-slate-700'
                      }`}
                    >
                      {f}
                    </button>
                  ))}
                </div>
              </div>

              {(mapFilter === 'ALL' || mapFilter === 'TRAFFIC') && (
                <div className="space-y-3">
                  <h3 className="text-sm font-bold text-slate-700 tracking-wide">TRAFFIC INTELLIGENCE</h3>
                  <div className="grid grid-cols-1 md:grid-cols-3 gap-3">
                    {traffic.map((t) => (
                      <div key={t.traffic_id} className="bg-white p-3 rounded-lg border border-sky-200 text-xs">
                        <div className="font-bold text-sky-700">TRAFFIC • {t.local_body}</div>
                        <div className="font-medium">{t.local_area} — {t.road_name}</div>
                        <div className="text-slate-500 mt-1">Vehicles: {t.vehicle_count} ({t.congestion_level})</div>
                        <div className="text-slate-400">{t.latitude}, {t.longitude}</div>
                      </div>
                    ))}
                  </div>
                </div>
              )}

              {(mapFilter === 'ALL' || mapFilter === 'UTILITIES') && (
                <div className="space-y-3">
                  <h3 className="text-sm font-bold text-slate-700 tracking-wide">UTILITIES INTELLIGENCE</h3>
                  <div className="grid grid-cols-1 md:grid-cols-3 gap-3">
                    {utilities.map((u) => (
                      <div key={u.utility_id} className="bg-white p-3 rounded-lg border border-amber-200 text-xs">
                        <div className="font-bold text-amber-700">UTILITIES • {u.local_body}</div>
                        <div className="font-medium">{u.local_area} — {u.monitoring_location}</div>
                        <div className="text-slate-500 mt-1">{u.consumption_diff_kwh} kWh ({u.consumption_level})</div>
                        <div className="text-slate-400">{u.latitude}, {u.longitude}</div>
                      </div>
                    ))}
                  </div>
                </div>
              )}

              {(mapFilter === 'ALL' || mapFilter === 'SAFETY') && (
                <div className="space-y-3">
                  <h3 className="text-sm font-bold text-slate-700 tracking-wide">PUBLIC SAFETY</h3>
                  <div className="grid grid-cols-1 md:grid-cols-3 gap-3">
                    {safety.map((s) => (
                      <div key={s.incident_id} className="bg-white p-3 rounded-lg border border-red-200 text-xs">
                        <div className="font-bold text-emerald-700">SAFETY • {s.local_body}</div>
                        <div className="font-medium">{s.local_area} — {s.incident_location}</div>
                        <div className="text-slate-500 mt-1">{s.incident_category} ({s.severity})</div>
                        <div className="text-slate-400">{s.latitude}, {s.longitude}</div>
                      </div>
                    ))}
                  </div>
                </div>
              )}
            </div>
          )}

          {page === 'predictions' && (
            <AIPredictionWorkspace traffic={traffic} utilities={utilities} initialDepartment={predictionDept} />
          )}

          {page === 'chatbot' && <ChatbotPage onReportSaved={loadData} />}
        </main>
      </div>
    </div>
  );
}

function Card({ title, value, sub, color }: { title: string; value: string; sub: string; color: string }) {
  return (
    <div className={`bg-white/80 backdrop-blur-md p-5 rounded-2xl border border-white/80 border-l-4 ${color} shadow-[0_4px_20px_rgba(15,23,42,0.05)] hover:shadow-[0_8px_28px_rgba(15,23,42,0.08)] transition-shadow`}>
      <div className="text-xs font-medium text-slate-500 uppercase">{title}</div>
      <div className="text-2xl font-bold text-slate-900 mt-1">{value}</div>
      <div className="text-xs text-slate-500 mt-1">{sub}</div>
    </div>
  );
}

function Table({ headers, rows }: { headers: string[]; rows: any[][] }) {
  return (
    <div className="bg-white/80 backdrop-blur-md rounded-2xl border border-white/80 shadow-[0_4px_20px_rgba(15,23,42,0.05)] overflow-x-auto">
      <table className="w-full text-left text-xs">
        <thead className="bg-slate-50 border-b border-slate-200 text-slate-600 uppercase">
          <tr>
            {headers.map((h, i) => (
              <th key={i} className="px-3 py-2.5 font-semibold">{h}</th>
            ))}
          </tr>
        </thead>
        <tbody className="divide-y divide-slate-100">
          {rows.map((row, idx) => (
            <tr key={idx} className="hover:bg-slate-50">
              {row.map((cell, cIdx) => (
                <td key={cIdx} className="px-3 py-2 text-slate-700 whitespace-nowrap">{cell}</td>
              ))}
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}

function TrafficReportForm({ onSuccess, onNavigatePrediction }: { onSuccess: () => void; onNavigatePrediction: () => void }) {
  const [msg, setMsg] = useState<{ type: 'ok' | 'err'; text: string } | null>(null);
  const [form, setForm] = useState({
    traffic_id: '',
    local_body: '',
    local_body_type: 'Municipality',
    local_area: '',
    road_name: '',
    vehicle_count: '',
    avg_speed_kmh: '',
    traffic_density: '',
    congestion_level: '',
  });

  const submit = async (e: React.FormEvent) => {
    e.preventDefault();
    setMsg(null);
    try {
      await api.createTrafficReport({
        ...form,
        vehicle_count: Number(form.vehicle_count),
        avg_speed_kmh: Number(form.avg_speed_kmh),
        traffic_density: Number(form.traffic_density),
      });
      setMsg({ type: 'ok', text: `Traffic report ${form.traffic_id} saved.` });
      setForm({
        traffic_id: '',
        local_body: '',
        local_body_type: 'Municipality',
        local_area: '',
        road_name: '',
        vehicle_count: '',
        avg_speed_kmh: '',
        traffic_density: '',
        congestion_level: '',
      });
      onSuccess();
    } catch (err: any) {
      setMsg({ type: 'err', text: err.message });
    }
  };

  return (
    <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
      <div className="bg-gradient-to-br from-white via-slate-50/70 to-sky-50/40 rounded-2xl border border-slate-200/80 shadow-md overflow-hidden">
        <div className="w-full px-5 py-3.5 text-left font-semibold text-sm text-slate-800">
          Add Traffic Intelligence Report
        </div>
        <form onSubmit={submit} className="p-4 border-t border-slate-200/80 grid grid-cols-1 sm:grid-cols-2 gap-2.5 text-xs">
            <input required placeholder="ID (e.g. TRF-021)" value={form.traffic_id} onChange={(e) => setForm({ ...form, traffic_id: e.target.value })} className="border border-slate-300 rounded-lg px-3 py-2 bg-white focus:outline-none focus:ring-2 focus:ring-sky-500/40 focus:border-sky-500 transition" />
            <input required placeholder="Local Body" value={form.local_body} onChange={(e) => setForm({ ...form, local_body: e.target.value })} className="border border-slate-300 rounded-lg px-3 py-2 bg-white focus:outline-none focus:ring-2 focus:ring-sky-500/40 focus:border-sky-500 transition" />
            <input required placeholder="Type" value={form.local_body_type} onChange={(e) => setForm({ ...form, local_body_type: e.target.value })} className="border border-slate-300 rounded-lg px-3 py-2 bg-white focus:outline-none focus:ring-2 focus:ring-sky-500/40 focus:border-sky-500 transition" />
            <input required placeholder="Area" value={form.local_area} onChange={(e) => setForm({ ...form, local_area: e.target.value })} className="border border-slate-300 rounded-lg px-3 py-2 bg-white focus:outline-none focus:ring-2 focus:ring-sky-500/40 focus:border-sky-500 transition" />
            <input required placeholder="Road" value={form.road_name} onChange={(e) => setForm({ ...form, road_name: e.target.value })} className="border border-slate-300 rounded-lg px-3 py-2 bg-white focus:outline-none focus:ring-2 focus:ring-sky-500/40 focus:border-sky-500 transition" />
            <input required type="number" placeholder="Vehicles" value={form.vehicle_count} onChange={(e) => setForm({ ...form, vehicle_count: e.target.value })} className="border border-slate-300 rounded-lg px-3 py-2 bg-white focus:outline-none focus:ring-2 focus:ring-sky-500/40 focus:border-sky-500 transition" />
            <input required type="number" step="0.1" placeholder="Speed (km/h)" value={form.avg_speed_kmh} onChange={(e) => setForm({ ...form, avg_speed_kmh: e.target.value })} className="border border-slate-300 rounded-lg px-3 py-2 bg-white focus:outline-none focus:ring-2 focus:ring-sky-500/40 focus:border-sky-500 transition" />
            <input required type="number" step="0.1" placeholder="Density %" value={form.traffic_density} onChange={(e) => setForm({ ...form, traffic_density: e.target.value })} className="border border-slate-300 rounded-lg px-3 py-2 bg-white focus:outline-none focus:ring-2 focus:ring-sky-500/40 focus:border-sky-500 transition" />
            <select required value={form.congestion_level} onChange={(e) => setForm({ ...form, congestion_level: e.target.value })} className="border border-slate-300 rounded-lg px-3 py-2 bg-white focus:outline-none focus:ring-2 focus:ring-sky-500/40 focus:border-sky-500 transition">
              <option value="" disabled hidden></option>
              <option value="LOW">LOW</option>
              <option value="MEDIUM">MEDIUM</option>
              <option value="HIGH">HIGH</option>
            </select>
            <div className="sm:col-span-2 flex items-center gap-3 pt-1">
              <button type="submit" className="px-4 py-2 bg-sky-600 text-white font-semibold rounded-lg shadow-sm hover:bg-sky-700 hover:shadow transition">
                Submit Traffic Report
              </button>
              {msg && <span className={msg.type === 'ok' ? 'text-emerald-600 font-medium' : 'text-red-600 font-medium'}>{msg.text}</span>}
            </div>
          </form>
      </div>
      <div className="bg-gradient-to-br from-white via-slate-50/70 to-sky-50/40 rounded-2xl border border-slate-200/80 shadow-md overflow-hidden flex flex-col justify-between">
        <div>
          <div className="px-5 py-3.5 font-semibold text-sm text-slate-800 border-b border-slate-200/80 flex items-center justify-between">
            <span className="flex items-center gap-2">
              <Brain className="w-4 h-4 text-sky-600" />
              Traffic AI Prediction
            </span>
            <span className="px-2.5 py-0.5 text-[11px] font-semibold rounded-full bg-sky-100 text-sky-700">
              1–7 Days Forecast
            </span>
          </div>
          <div className="p-5 space-y-3 text-xs text-slate-600">
            <p className="leading-relaxed">
              Leverage historical traffic intelligence data to forecast future traffic conditions across all 10 monitored municipalities. Generate AI-powered predictions for upcoming vehicle counts, traffic density, average speed, and congestion trends.
            </p>
            <ul className="space-y-1.5 list-disc list-inside text-slate-700">
              <li>Forecast traffic conditions from 1 day up to 7 days.</li>
              <li>Analyse historical vehicle count and traffic patterns.</li>
              <li>Predict upcoming congestion and traffic density trends.</li>
              <li>Support predictions across the available municipalities and their monitored roads.</li>
              <li>Provide data-driven insights for future traffic planning.</li>
            </ul>
          </div>
        </div>
        <div className="px-5 pb-5">
          <button
            type="button"
            onClick={onNavigatePrediction}
            className="px-4 py-2 bg-sky-600 text-white text-xs font-semibold rounded-lg shadow-sm hover:bg-sky-700 hover:shadow transition"
          >
            Go to AI Prediction →
          </button>
        </div>
      </div>
    </div>
  );
}

function UtilitiesReportForm({ onSuccess, onNavigatePrediction }: { onSuccess: () => void; onNavigatePrediction: () => void }) {
  const [msg, setMsg] = useState<{ type: 'ok' | 'err'; text: string } | null>(null);
  const [form, setForm] = useState({
    utility_id: '',
    local_body: '',
    local_area: '',
    monitoring_location: '',
    meter_id: '',
    previous_reading_kwh: '',
    current_reading_kwh: '',
    consumption_diff_kwh: '',
    consumption_level: '',
  });

  const submit = async (e: React.FormEvent) => {
    e.preventDefault();
    setMsg(null);
    try {
      await api.createUtilitiesReport({
        ...form,
        previous_reading_kwh: Number(form.previous_reading_kwh),
        current_reading_kwh: Number(form.current_reading_kwh),
        consumption_diff_kwh: Number(form.consumption_diff_kwh),
      });
      setMsg({ type: 'ok', text: `Utilities report ${form.utility_id} saved.` });
      setForm({
        utility_id: '',
        local_body: '',
        local_area: '',
        monitoring_location: '',
        meter_id: '',
        previous_reading_kwh: '',
        current_reading_kwh: '',
        consumption_diff_kwh: '',
        consumption_level: '',
      });
      onSuccess();
    } catch (err: any) {
      setMsg({ type: 'err', text: err.message });
    }
  };

  return (
    <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
      <div className="bg-gradient-to-br from-white via-slate-50/70 to-sky-50/40 rounded-2xl border border-slate-200/80 shadow-md overflow-hidden">
        <div className="w-full px-5 py-3.5 text-left font-semibold text-sm text-slate-800">
          Add Utilities Intelligence Report
        </div>
        <form onSubmit={submit} className="p-4 border-t border-slate-200/80 grid grid-cols-1 sm:grid-cols-2 gap-2.5 text-xs">
          <input required placeholder="ID" value={form.utility_id} onChange={(e) => setForm({ ...form, utility_id: e.target.value })} className="border border-slate-300 rounded-lg px-3 py-2 bg-white focus:outline-none focus:ring-2 focus:ring-sky-500/40 focus:border-sky-500 transition" />
          <input required placeholder="Local Body" value={form.local_body} onChange={(e) => setForm({ ...form, local_body: e.target.value })} className="border border-slate-300 rounded-lg px-3 py-2 bg-white focus:outline-none focus:ring-2 focus:ring-sky-500/40 focus:border-sky-500 transition" />
          <input required placeholder="Area" value={form.local_area} onChange={(e) => setForm({ ...form, local_area: e.target.value })} className="border border-slate-300 rounded-lg px-3 py-2 bg-white focus:outline-none focus:ring-2 focus:ring-sky-500/40 focus:border-sky-500 transition" />
          <input required placeholder="Monitoring Location" value={form.monitoring_location} onChange={(e) => setForm({ ...form, monitoring_location: e.target.value })} className="border border-slate-300 rounded-lg px-3 py-2 bg-white focus:outline-none focus:ring-2 focus:ring-sky-500/40 focus:border-sky-500 transition" />
          <input required placeholder="Meter ID" value={form.meter_id} onChange={(e) => setForm({ ...form, meter_id: e.target.value })} className="border border-slate-300 rounded-lg px-3 py-2 bg-white focus:outline-none focus:ring-2 focus:ring-sky-500/40 focus:border-sky-500 transition" />
          <input required type="number" step="0.1" placeholder="Prev (kWh)" value={form.previous_reading_kwh} onChange={(e) => setForm({ ...form, previous_reading_kwh: e.target.value })} className="border border-slate-300 rounded-lg px-3 py-2 bg-white focus:outline-none focus:ring-2 focus:ring-sky-500/40 focus:border-sky-500 transition" />
          <input required type="number" step="0.1" placeholder="Curr (kWh)" value={form.current_reading_kwh} onChange={(e) => setForm({ ...form, current_reading_kwh: e.target.value })} className="border border-slate-300 rounded-lg px-3 py-2 bg-white focus:outline-none focus:ring-2 focus:ring-sky-500/40 focus:border-sky-500 transition" />
          <input required type="number" step="0.1" placeholder="Diff (kWh)" value={form.consumption_diff_kwh} onChange={(e) => setForm({ ...form, consumption_diff_kwh: e.target.value })} className="border border-slate-300 rounded-lg px-3 py-2 bg-white focus:outline-none focus:ring-2 focus:ring-sky-500/40 focus:border-sky-500 transition" />
          <select required value={form.consumption_level} onChange={(e) => setForm({ ...form, consumption_level: e.target.value })} className="border border-slate-300 rounded-lg px-3 py-2 bg-white focus:outline-none focus:ring-2 focus:ring-sky-500/40 focus:border-sky-500 transition">
            <option value="" disabled hidden></option>
            <option value="LOW">LOW</option>
            <option value="NORMAL">NORMAL</option>
            <option value="HIGH">HIGH</option>
          </select>
          <div className="sm:col-span-2 flex items-center gap-3 pt-1">
            <button type="submit" className="px-4 py-2 bg-sky-600 text-white font-semibold rounded-lg shadow-sm hover:bg-sky-700 hover:shadow transition">
              Submit Utilities Report
            </button>
            {msg && <span className={msg.type === 'ok' ? 'text-emerald-600 font-medium' : 'text-red-600 font-medium'}>{msg.text}</span>}
          </div>
        </form>
      </div>
      <div className="bg-gradient-to-br from-white via-slate-50/70 to-amber-50/40 rounded-2xl border border-slate-200/80 shadow-md overflow-hidden flex flex-col justify-between">
        <div>
          <div className="px-5 py-3.5 font-semibold text-sm text-slate-800 border-b border-slate-200/80 flex items-center justify-between">
            <span className="flex items-center gap-2">
              <Brain className="w-4 h-4 text-amber-600" />
              Utilities AI Prediction
            </span>
            <span className="px-2.5 py-0.5 text-[11px] font-semibold rounded-full bg-amber-100 text-amber-800">
              1–7 Days Forecast
            </span>
          </div>
          <div className="p-5 space-y-3 text-xs text-slate-600">
            <p className="leading-relaxed">
              Transform historical electricity consumption data into actionable forecasts. Analyse previous and current power readings to predict future electricity usage patterns and identify potential consumption trends across the available municipalities and monitored areas.
            </p>
            <ul className="space-y-1.5 list-disc list-inside text-slate-700">
              <li>Forecast electricity usage from 1 day up to 7 days.</li>
              <li>Analyse historical electricity consumption patterns.</li>
              <li>Predict future power usage and consumption trends.</li>
              <li>Evaluate changes in electricity consumption using available meter readings.</li>
              <li>Support data-driven utility planning and resource management.</li>
            </ul>
          </div>
        </div>
        <div className="px-5 pb-5">
          <button
            type="button"
            onClick={onNavigatePrediction}
            className="px-4 py-2 bg-amber-600 text-white text-xs font-semibold rounded-lg shadow-sm hover:bg-amber-700 hover:shadow transition"
          >
            Go to AI Prediction →
          </button>
        </div>
      </div>
    </div>
  );
}

function SafetyReportForm({ onSuccess }: { onSuccess: () => void }) {
  const [msg, setMsg] = useState<{ type: 'ok' | 'err'; text: string } | null>(null);
  const idInputRef = React.useRef<HTMLInputElement>(null);
  const [form, setForm] = useState({
    incident_id: '',
    local_body: '',
    local_body_type: 'Municipality',
    local_area: '',
    incident_location: '',
    incident_category: '',
    severity: '',
    incident_status: 'Reported',
  });

  const submit = async (e: React.FormEvent) => {
    e.preventDefault();
    setMsg(null);
    try {
      await api.createSafetyReport(form);
      setMsg({ type: 'ok', text: `Public Safety report ${form.incident_id} saved.` });
      setForm({
        incident_id: '',
        local_body: '',
        local_body_type: 'Municipality',
        local_area: '',
        incident_location: '',
        incident_category: '',
        severity: '',
        incident_status: 'Reported',
      });
      onSuccess();
    } catch (err: any) {
      setMsg({ type: 'err', text: err.message });
    }
  };

  return (
    <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
      <div className="bg-gradient-to-br from-white via-slate-50/70 to-sky-50/40 rounded-2xl border border-slate-200/80 shadow-md overflow-hidden">
        <div className="w-full px-5 py-3.5 text-left font-semibold text-sm text-slate-800">
          Add Public Safety Report
        </div>
        <form onSubmit={submit} className="p-4 border-t border-slate-200/80 grid grid-cols-1 sm:grid-cols-2 gap-2.5 text-xs">
          <input ref={idInputRef} required placeholder="ID (e.g. INC-006)" value={form.incident_id} onChange={(e) => setForm({ ...form, incident_id: e.target.value })} className="border border-slate-300 rounded-lg px-3 py-2 bg-white focus:outline-none focus:ring-2 focus:ring-sky-500/40 focus:border-sky-500 transition" />
          <input required placeholder="Local Body" value={form.local_body} onChange={(e) => setForm({ ...form, local_body: e.target.value })} className="border border-slate-300 rounded-lg px-3 py-2 bg-white focus:outline-none focus:ring-2 focus:ring-sky-500/40 focus:border-sky-500 transition" />
          <input required placeholder="Type" value={form.local_body_type} onChange={(e) => setForm({ ...form, local_body_type: e.target.value })} className="border border-slate-300 rounded-lg px-3 py-2 bg-white focus:outline-none focus:ring-2 focus:ring-sky-500/40 focus:border-sky-500 transition" />
          <input required placeholder="Area" value={form.local_area} onChange={(e) => setForm({ ...form, local_area: e.target.value })} className="border border-slate-300 rounded-lg px-3 py-2 bg-white focus:outline-none focus:ring-2 focus:ring-sky-500/40 focus:border-sky-500 transition" />
          <input required placeholder="Incident Location" value={form.incident_location} onChange={(e) => setForm({ ...form, incident_location: e.target.value })} className="border border-slate-300 rounded-lg px-3 py-2 bg-white focus:outline-none focus:ring-2 focus:ring-sky-500/40 focus:border-sky-500 transition" />
          <input required placeholder="Incident Type" value={form.incident_category} onChange={(e) => setForm({ ...form, incident_category: e.target.value })} className="border border-slate-300 rounded-lg px-3 py-2 bg-white focus:outline-none focus:ring-2 focus:ring-sky-500/40 focus:border-sky-500 transition" />
          <select required value={form.severity} onChange={(e) => setForm({ ...form, severity: e.target.value })} className="border border-slate-300 rounded-lg px-3 py-2 bg-white focus:outline-none focus:ring-2 focus:ring-sky-500/40 focus:border-sky-500 transition">
            <option value="" disabled hidden></option>
            <option value="LOW">LOW</option>
            <option value="MEDIUM">MEDIUM</option>
            <option value="HIGH">HIGH</option>
          </select>
          <div className="sm:col-span-2 flex items-center gap-3 pt-1">
            <button type="submit" className="px-4 py-2 bg-sky-600 text-white font-semibold rounded-lg shadow-sm hover:bg-sky-700 hover:shadow transition">
              Submit Public Safety Report
            </button>
            {msg && <span className={msg.type === 'ok' ? 'text-emerald-600 font-medium' : 'text-red-600 font-medium'}>{msg.text}</span>}
          </div>
        </form>
      </div>
      <div className="bg-gradient-to-br from-white via-slate-50/70 to-red-50/40 rounded-2xl border border-slate-200/80 shadow-md overflow-hidden flex flex-col justify-between">
        <div>
          <div className="px-5 py-3.5 font-semibold text-sm text-slate-800 border-b border-slate-200/80 flex items-center gap-2">
            <ShieldAlert className="w-4 h-4 text-red-600" />
            Public Safety &amp; Community Reporting
          </div>
          <div className="p-5 space-y-3 text-xs text-slate-600">
            <p className="leading-relaxed">
              Help make our communities safer by staying informed about public safety incidents and reporting issues that require attention. Our Public Safety monitoring system helps track reported incidents and supports better awareness of local safety conditions.
            </p>
            <ul className="space-y-1.5 list-disc list-inside text-slate-700">
              <li><strong>Public Safety Incidents:</strong> View and monitor available public safety incident records.</li>
              <li><strong>Incident Reporting:</strong> Report safety-related issues that require attention.</li>
              <li><strong>Road Damage:</strong> Report damaged roads, potholes, and unsafe road conditions.</li>
              <li><strong>Public Infrastructure Issues:</strong> Report damaged streetlights, broken public facilities, and other infrastructure-related problems.</li>
              <li><strong>Community Safety:</strong> Help identify and communicate local safety concerns.</li>
            </ul>
            <p className="text-[11px] text-slate-500 italic">
              Notice a public safety issue in your area? Report it through the existing reporting system to help bring it to the attention of the relevant authorities.
            </p>
          </div>
        </div>
        <div className="px-5 pb-5">
          <button
            type="button"
            onClick={() => idInputRef.current?.focus()}
            className="px-4 py-2 bg-red-600 text-white text-xs font-semibold rounded-lg shadow-sm hover:bg-red-700 hover:shadow transition"
          >
            Report a Public Safety Issue →
          </button>
        </div>
      </div>
    </div>
  );
}

function ChatbotPage({ onReportSaved }: { onReportSaved: () => void }) {
  const [messages, setMessages] = useState<any[]>([
    {
      role: 'assistant',
      content: 'Hello! I am the Smart-City-Monitoring AI Assistant. You can ask about Traffic, Utilities, or Public Safety data, or report an issue in English, Tamil, or Tanglish.',
    },
  ]);
  const [input, setInput] = useState('');
  const [loading, setLoading] = useState(false);
  const [listening, setListening] = useState(false);
  const [htmlViewData, setHtmlViewData] = useState<{ title: string; records: any[] } | null>(null);
  const [htmlSearch, setHtmlSearch] = useState('');
  const chatContainerRef = React.useRef<HTMLDivElement>(null);
  const chatEndRef = React.useRef<HTMLDivElement>(null);
  const recognitionRef = React.useRef<any>(null);
  const [userScrolledUp, setUserScrolledUp] = useState(false);

  useEffect(() => {
    if (!userScrolledUp && !htmlViewData) {
      chatEndRef.current?.scrollIntoView({ behavior: 'smooth' });
    }
  }, [messages, loading, htmlViewData]);

  const handleChatScroll = () => {
    const el = chatContainerRef.current;
    if (!el) return;
    const distanceFromBottom = el.scrollHeight - el.scrollTop - el.clientHeight;
    setUserScrolledUp(distanceFromBottom > 80);
  };

  const sendMessage = async (textToSend?: string) => {
    const msgText = (textToSend ?? input).trim();
    if (!msgText || loading) return;
    setUserScrolledUp(false);
    const nextHistory = [...messages, { role: 'user', content: msgText }];
    setMessages(nextHistory);
    setInput('');
    setLoading(true);
    try {
      const res = await api.sendChatMessage(
        msgText,
        nextHistory.map((m) => ({ role: m.role, content: m.content })),
      );
      if (res.intent === 'hide_data') {
        setHtmlViewData(null);
      }
      setMessages((prev) => [
        ...prev,
        {
          role: 'assistant',
          content: res.reply,
          department: res.department,
          show_html_view: res.show_html_view,
          retrieved_domain: res.retrieved_domain,
          retrieved_records: res.retrieved_records,
          report_preview: res.report_preview,
          dataset_preview: res.dataset_preview,
        },
      ]);
    } catch (err: any) {
      setMessages((prev) => [...prev, { role: 'assistant', content: `Error: ${err.message}` }]);
    } finally {
      setLoading(false);
    }
  };

  const startVoiceInput = () => {
    if (listening && recognitionRef.current) {
      recognitionRef.current.stop();
      setListening(false);
      return;
    }
    const SpeechRec = (window as any).SpeechRecognition || (window as any).webkitSpeechRecognition;
    if (!SpeechRec) {
      setMessages((prev) => [
        ...prev,
        { role: 'assistant', content: 'Voice recognition is not supported in this browser. Please type your message.' },
      ]);
      return;
    }
    const rec = new SpeechRec();
    rec.lang = 'en-IN';
    rec.interimResults = false;
    rec.maxAlternatives = 1;
    recognitionRef.current = rec;
    setListening(true);
    rec.onresult = (e: any) => {
      const transcript = e.results[0][0].transcript;
      setInput((prev) => (prev ? `${prev} ${transcript}` : transcript));
      setListening(false);
    };
    rec.onerror = (e: any) => {
      setListening(false);
      if (e.error === 'not-allowed' || e.error === 'service-not-allowed') {
        setMessages((prev) => [
          ...prev,
          { role: 'assistant', content: 'Microphone permission was denied. Please allow microphone access in your browser settings.' },
        ]);
      }
    };
    rec.onend = () => setListening(false);
    rec.start();
  };

  const submitPreviewReport = async (msgIdx: number, preview: any) => {
    try {
      const dept = preview.department;
      const d = preview.data;
      if (dept === 'Traffic') {
        await api.createTrafficReport(d);
      } else if (dept === 'Utilities') {
        await api.createUtilitiesReport(d);
      } else {
        await api.createSafetyReport(d);
      }
      onReportSaved();
      setMessages((prev) =>
        prev.map((m, i) => (i === msgIdx ? { ...m, report_preview: null, submitted: true } : m)),
      );
      setMessages((prev) => [
        ...prev,
        { role: 'assistant', content: `Report saved successfully to ${dept}! The dataset has been updated.` },
      ]);
    } catch (err: any) {
      setMessages((prev) => [...prev, { role: 'assistant', content: `Submission failed: ${err.message}` }]);
    }
  };

  const submitDatasetPreview = async (msgIdx: number, dsPreview: any) => {
    try {
      const res = await api.submitChatbotDataset(dsPreview.department, dsPreview.records || []);
      onReportSaved();
      setMessages((prev) =>
        prev.map((m, i) => (i === msgIdx ? { ...m, dataset_preview: null } : m)),
      );
      setMessages((prev) => [
        ...prev,
        {
          role: 'assistant',
          content: `Successfully added ${res.inserted_count} ${res.department} records${res.skipped_duplicates ? ` (${res.skipped_duplicates} duplicates skipped)` : ''}. You can now view the updated dataset on the ${res.department} page.`,
        },
      ]);
    } catch (err: any) {
      setMessages((prev) => [...prev, { role: 'assistant', content: `Dataset insertion failed: ${err.message}` }]);
    }
  };

  return (
    <div className="flex flex-col h-[calc(100vh-8rem)] bg-white rounded-2xl border border-slate-200 shadow-sm overflow-hidden">
      <div className="px-5 py-3.5 border-b border-slate-200 flex items-center justify-between bg-slate-50">
        <div>
          <h2 className="font-bold text-slate-800 text-sm">Smart-City AI Reporting Agent</h2>
          <p className="text-xs text-slate-500">Multilingual (English / Tamil / Tanglish) • RAG + Agentic Reporting</p>
        </div>
        <button
          onClick={() => {
            setMessages([messages[0]]);
            setHtmlViewData(null);
          }}
          className="text-xs text-slate-500 hover:text-slate-800"
        >
          Clear Chat
        </button>
      </div>

      {htmlViewData ? (
        <div className="flex-1 p-5 overflow-y-auto space-y-4">
          <div className="flex items-center justify-between">
            <div>
              <h3 className="text-base font-bold text-slate-800">{htmlViewData.title} — HTML View</h3>
              <p className="text-xs text-slate-500">
                Showing {htmlViewData.records.filter((r) => JSON.stringify(r).toLowerCase().includes(htmlSearch.toLowerCase())).length} of {htmlViewData.records.length} retrieved records
              </p>
            </div>
            <button
              onClick={() => setHtmlViewData(null)}
              className="px-3 py-1.5 bg-navy-900 text-white text-xs font-semibold rounded-lg hover:bg-navy-800"
            >
              Back to Chat
            </button>
          </div>
          <input
            type="text"
            placeholder="Search retrieved records..."
            value={htmlSearch}
            onChange={(e) => setHtmlSearch(e.target.value)}
            className="w-full max-w-sm border border-slate-300 rounded-lg px-3 py-2 text-xs bg-white"
          />
          {(() => {
            const filtered = htmlViewData.records.filter((r) =>
              JSON.stringify(r).toLowerCase().includes(htmlSearch.toLowerCase()),
            );
            const cols = filtered.length > 0 ? Object.keys(filtered[0]) : [];
            return cols.length > 0 ? (
              <Table headers={cols} rows={filtered.map((r) => cols.map((c) => String(r[c] ?? '')))} />
            ) : (
              <div className="bg-slate-50 p-6 rounded-xl border border-slate-200 text-sm text-slate-500">
                No matching records found.
              </div>
            );
          })()}
        </div>
      ) : (
        <div
          ref={chatContainerRef}
          onScroll={handleChatScroll}
          className="flex-1 p-5 overflow-y-auto space-y-4"
        >
          {messages.map((m, idx) => (
            <div key={idx} className={`flex ${m.role === 'user' ? 'justify-end' : 'justify-start'}`}>
              <div
                className={`max-w-2xl rounded-2xl px-4 py-3 text-sm space-y-2 ${
                  m.role === 'user' ? 'bg-sky-600 text-white' : 'bg-slate-100 text-slate-800'
                }`}
              >
                {m.department && (
                  <span className="inline-block px-2 py-0.5 text-[10px] font-bold rounded-full bg-sky-100 text-sky-800">
                    {m.department}
                  </span>
                )}
                <p className="whitespace-pre-wrap">{m.content}</p>
                {m.show_html_view && m.retrieved_records?.length > 0 && (
                  <div className="mt-2 space-y-2">
                    <div className="bg-white rounded-xl border border-slate-200 overflow-x-auto">
                      <table className="w-full text-left text-[11px]">
                        <thead className="bg-slate-50 border-b border-slate-200 text-slate-600">
                          <tr>
                            {Object.keys(m.retrieved_records[0]).slice(0, 5).map((col) => (
                              <th key={col} className="px-2.5 py-1.5 font-semibold">{col}</th>
                            ))}
                          </tr>
                        </thead>
                        <tbody className="divide-y divide-slate-100">
                          {m.retrieved_records.slice(0, 5).map((rec: any, rIdx: number) => (
                            <tr key={rIdx}>
                              {Object.keys(m.retrieved_records[0]).slice(0, 5).map((col) => (
                                <td key={col} className="px-2.5 py-1.5 text-slate-700 whitespace-nowrap">
                                  {String(rec[col] ?? '')}
                                </td>
                              ))}
                            </tr>
                          ))}
                        </tbody>
                      </table>
                    </div>
                    <button
                      onClick={() => {
                        setHtmlSearch('');
                        setHtmlViewData({ title: m.retrieved_domain || 'Retrieved Data', records: m.retrieved_records });
                      }}
                      className="px-3 py-1.5 bg-navy-900 text-white text-xs font-semibold rounded-lg hover:bg-navy-800"
                    >
                      HTML View ({m.retrieved_records.length} records)
                    </button>
                  </div>
                )}
                {m.report_preview && (
                  <div className="mt-2 p-3 bg-white rounded-xl border border-slate-200 text-xs text-slate-700 space-y-1.5">
                    <div className="font-bold text-slate-900">Generated {m.report_preview.department} Report</div>
                    {Object.entries(m.report_preview.data || {}).map(([k, v]) => (
                      <div key={k}><span className="font-semibold">{k}:</span> {String(v)}</div>
                    ))}
                    <div className="flex gap-2 pt-2">
                      <button
                        onClick={() => submitPreviewReport(idx, m.report_preview)}
                        className="px-3 py-1.5 bg-emerald-600 text-white font-semibold rounded-lg hover:bg-emerald-700"
                      >
                        Submit Report
                      </button>
                      <button
                        onClick={() => setMessages((prev) => prev.map((x, i) => (i === idx ? { ...x, report_preview: null } : x)))}
                        className="px-3 py-1.5 bg-slate-200 text-slate-700 font-semibold rounded-lg hover:bg-slate-300"
                      >
                        Cancel
                      </button>
                    </div>
                  </div>
                )}
                {m.dataset_preview && (
                  <div className="mt-2 p-3 bg-white rounded-xl border border-slate-200 text-xs text-slate-700 space-y-1.5">
                    <div className="font-bold text-slate-900">Dataset Ready for {m.dataset_preview.department}</div>
                    <div><strong>Department:</strong> {m.dataset_preview.department}</div>
                    <div><strong>Records:</strong> {(m.dataset_preview.records || []).length}</div>
                    <div className="flex gap-2 pt-2">
                      <button
                        onClick={() => submitDatasetPreview(idx, m.dataset_preview)}
                        className="px-3 py-1.5 bg-emerald-600 text-white font-semibold rounded-lg hover:bg-emerald-700"
                      >
                        Add Dataset
                      </button>
                      <button
                        onClick={() => setMessages((prev) => prev.map((x, i) => (i === idx ? { ...x, dataset_preview: null } : x)))}
                        className="px-3 py-1.5 bg-slate-200 text-slate-700 font-semibold rounded-lg hover:bg-slate-300"
                      >
                        Cancel
                      </button>
                    </div>
                  </div>
                )}
              </div>
            </div>
          ))}
          {loading && <div className="text-xs text-slate-400">AI is thinking...</div>}
          <div ref={chatEndRef} />
        </div>
      )}

      <form
        onSubmit={(e) => {
          e.preventDefault();
          sendMessage();
        }}
        className="p-4 border-t border-slate-200 flex items-center gap-2 bg-slate-50"
      >
        <button
          type="button"
          onClick={startVoiceInput}
          title="Voice Input (Tamil / English)"
          className={`p-2.5 rounded-lg border ${listening ? 'bg-red-500 text-white border-red-500' : 'bg-white text-slate-600 border-slate-300 hover:bg-slate-100'}`}
        >
          <Mic className="w-4 h-4" />
        </button>
        <input
          type="text"
          value={input}
          onChange={(e) => setInput(e.target.value)}
          placeholder="Type in Tamil, English, or Tanglish... (e.g. Show all Traffic Data)"
          className="flex-1 border border-slate-300 rounded-lg px-3.5 py-2 text-sm bg-white focus:outline-none focus:ring-2 focus:ring-sky-500"
        />
        <button
          type="submit"
          disabled={loading}
          className="px-4 py-2 bg-sky-600 text-white rounded-lg text-sm font-semibold hover:bg-sky-700 flex items-center gap-1.5 disabled:opacity-50"
        >
          <Send className="w-4 h-4" /> Send
        </button>
      </form>
    </div>
  );
}

function AIPredictionWorkspace({
  traffic,
  utilities,
}: {
  traffic: any[];
  utilities: any[];
  initialDepartment?: 'Traffic Intelligence' | 'Utilities Intelligence';
}) {
  const [department, setDepartment] = useState<'' | 'Traffic Intelligence' | 'Utilities Intelligence'>('');
  const [localBody, setLocalBody] = useState('');
  const [localArea, setLocalArea] = useState('');
  const [roadName, setRoadName] = useState('');
  const [horizonDays, setHorizonDays] = useState<string>('');
  const [historyData, setHistoryData] = useState<any>(null);
  const [result, setResult] = useState<any>(null);
  const [loading, setLoading] = useState(false);

  const sourceRows = department === 'Traffic Intelligence' ? traffic : department === 'Utilities Intelligence' ? utilities : [];
  const municipalities = Array.from(new Set(sourceRows.map((r) => r.local_body))).sort();
  const areas = Array.from(
    new Set(sourceRows.filter((r) => r.local_body === localBody).map((r) => r.local_area)),
  ).sort();
  const roads =
    department === 'Traffic Intelligence'
      ? Array.from(
          new Set(
            traffic
              .filter((r) => r.local_body === localBody && r.local_area === localArea)
              .map((r) => r.road_name),
          ),
        ).sort()
      : [];

  useEffect(() => {
    setLocalBody('');
    setLocalArea('');
    setRoadName('');
  }, [department]);

  useEffect(() => {
    if (!localBody) {
      setLocalArea('');
      setRoadName('');
      return;
    }
    if (areas.length === 1) {
      setLocalArea(areas[0]);
    } else {
      setLocalArea('');
    }
    setRoadName('');
  }, [localBody, department]);

  useEffect(() => {
    if (department !== 'Traffic Intelligence' || !localBody || !localArea) {
      setRoadName('');
      return;
    }
    if (roads.length === 1) {
      setRoadName(roads[0]);
    } else {
      setRoadName('');
    }
  }, [localArea, localBody, department]);

  useEffect(() => {
    if (!department || !localBody || !localArea) {
      setHistoryData(null);
      setResult(null);
      return;
    }
    api
      .getMlHistory(department, localBody, localArea, department === 'Traffic Intelligence' ? roadName : undefined)
      .then(setHistoryData)
      .catch(() => setHistoryData(null));
    setResult(null);
  }, [department, localBody, localArea, roadName]);

  const handlePredict = async () => {
    if (!department || !localBody || !localArea || !horizonDays) return;
    setLoading(true);
    try {
      const res = await api.runMlPredict({
        department,
        local_body: localBody,
        local_area: localArea,
        road_name: department === 'Traffic Intelligence' ? roadName : undefined,
        horizon_days: Number(horizonDays),
      });
      setResult(res);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="space-y-6">
      <div>
        <h2 className="text-xl font-bold text-slate-800">AI Prediction & Forecasting</h2>
        <p className="text-xs text-slate-500">Machine Learning forecasting powered by historical database records</p>
      </div>

      {/* Unified Prediction Workspace */}
      <div className="bg-white p-6 rounded-2xl border border-slate-200 shadow-sm space-y-5">
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4 text-xs">
          <div>
            <label className="block font-semibold text-slate-700 mb-1">Select Department</label>
            <select
              value={department}
              onChange={(e) => setDepartment(e.target.value as any)}
              className="w-full border border-slate-300 rounded-lg px-3 py-2 bg-white"
            >
              <option value="">Select Department</option>
              <option value="Traffic Intelligence">Traffic Intelligence</option>
              <option value="Utilities Intelligence">Utilities Intelligence</option>
            </select>
          </div>

          <div>
            <label className="block font-semibold text-slate-700 mb-1">Municipality / Local Body</label>
            <select
              value={localBody}
              onChange={(e) => setLocalBody(e.target.value)}
              className="w-full border border-slate-300 rounded-lg px-3 py-2 bg-white"
            >
              <option value="">Select Municipality</option>
              {municipalities.map((m) => (
                <option key={m} value={m}>{m}</option>
              ))}
            </select>
          </div>

          <div>
            <label className="block font-semibold text-slate-700 mb-1">Area / Monitoring Location</label>
            <select
              value={localArea}
              onChange={(e) => setLocalArea(e.target.value)}
              className="w-full border border-slate-300 rounded-lg px-3 py-2 bg-white"
            >
              <option value="">Select Area</option>
              {areas.map((a) => (
                <option key={a} value={a}>{a}</option>
              ))}
            </select>
          </div>

          {department === 'Traffic Intelligence' && (
            <div>
              <label className="block font-semibold text-slate-700 mb-1">Select Road</label>
              <select
                value={roadName}
                onChange={(e) => setRoadName(e.target.value)}
                className="w-full border border-slate-300 rounded-lg px-3 py-2 bg-white"
              >
                <option value="">Select Road</option>
                {roads.map((r) => (
                  <option key={r} value={r}>{r}</option>
                ))}
              </select>
            </div>
          )}

          <div>
            <label className="block font-semibold text-slate-700 mb-1">Prediction Period</label>
            <select
              value={horizonDays}
              onChange={(e) => setHorizonDays(e.target.value)}
              className="w-full border border-slate-300 rounded-lg px-3 py-2 bg-white"
            >
              <option value="">Select Period</option>
              <option value="1">1 Day</option>
              <option value="2">2 Days</option>
              <option value="3">3 Days</option>
              <option value="7">7 Days</option>
            </select>
          </div>
        </div>

        {/* Historical Dataset Preview */}
        {historyData && (
          <div className="bg-slate-50 p-4 rounded-xl border border-slate-200 space-y-2 text-xs">
            <div className="flex flex-wrap items-center justify-between gap-2">
              <span className="font-semibold text-slate-800">Historical Dataset Preview</span>
              <span className="text-slate-500">
                Records Found: <strong>{historyData.count}</strong> | Date Range: <strong>{historyData.date_range}</strong>
              </span>
            </div>
            {historyData.latest && (
              <div className="text-slate-600">
                Latest Reading:{' '}
                {department === 'Traffic Intelligence'
                  ? `Vehicles: ${historyData.latest.vehicle_count}, Speed: ${historyData.latest.avg_speed_kmh} km/h, Density: ${historyData.latest.traffic_density}%, Congestion: ${historyData.latest.congestion_level}`
                  : `Meter: ${historyData.latest.meter_id}, Previous: ${historyData.latest.previous_reading_kwh} kW, Current: ${historyData.latest.current_reading_kwh} kW, Diff: ${historyData.latest.consumption_diff_kwh} kW (${historyData.latest.consumption_level})`}
              </div>
            )}
          </div>
        )}

        <div>
          <button
            onClick={handlePredict}
            disabled={loading || !department || !localBody || !localArea || !horizonDays}
            className="px-6 py-2.5 bg-sky-600 text-white text-sm font-bold rounded-xl shadow-sm hover:bg-sky-700 transition disabled:opacity-50"
          >
            {loading ? 'Running ML Model...' : 'PREDICT'}
          </button>
        </div>
      </div>

      {/* Prediction Results & Graph */}
      {result && result.status === 'Insufficient Data' && (
        <div className="p-4 bg-amber-50 border border-amber-200 text-amber-800 rounded-xl text-sm">
          {result.message}
        </div>
      )}

      {result && result.status === 'Success' && (
        <div className="space-y-6">
          <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
            <Card
              title="Historical Condition"
              value={result.historical_condition}
              sub={`Records Used: ${result.records_used}`}
              color="border-l-slate-400"
            />
            <Card
              title={`Predicted (${result.horizon_days} Day${result.horizon_days > 1 ? 's' : ''})`}
              value={result.predicted_condition}
              sub={result.model}
              color="border-l-sky-500"
            />
            {department === 'Traffic Intelligence' ? (
              <>
                <Card
                  title="Expected Vehicles"
                  value={String(result.summary.vehicle_count)}
                  sub={`Speed: ${result.summary.avg_speed_kmh} km/h | Density: ${result.summary.traffic_density}%`}
                  color="border-l-purple-500"
                />
                <Card
                  title="Model Error (MAE)"
                  value={`${result.metrics.mae_vehicles} veh`}
                  sub="Time-index Ridge Regression"
                  color="border-l-emerald-500"
                />
              </>
            ) : (
              <>
                <Card
                  title="Predicted Current kW"
                  value={`${result.summary.predicted_current_kw} kW`}
                  sub={`Expected Change: ${result.summary.predicted_diff_kw} kW`}
                  color="border-l-amber-500"
                />
                <Card
                  title="Baseline Diff"
                  value={`${result.metrics.baseline_diff_kw} kW`}
                  sub="Meter Trend Estimate"
                  color="border-l-emerald-500"
                />
              </>
            )}
          </div>

          <div className="bg-white p-5 rounded-xl border border-slate-200">
            <h3 className="font-semibold text-slate-800">Historical vs Predicted Forecast</h3>
            <p className="text-xs text-slate-500 mb-4">{result.note}</p>
            <div className="h-64">
              <ResponsiveContainer width="100%" height="100%">
                <LineChart data={result.chart_data}>
                  <CartesianGrid strokeDasharray="3 3" />
                  <XAxis dataKey="label" tick={{ fontSize: 11 }} />
                  <YAxis />
                  <Tooltip />
                  <Legend />
                  <Line type="monotone" dataKey="actual" name="Historical Actual" stroke="#0ea5e9" strokeWidth={2} />
                  <Line type="monotone" dataKey="predicted" name="ML Predicted" stroke="#8b5cf6" strokeWidth={2} strokeDasharray="5 5" />
                </LineChart>
              </ResponsiveContainer>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
