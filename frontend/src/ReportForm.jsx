import React, { useState } from "react";
import { api } from "./api.js";

const LOCATION_TREE = {
  chenggong: {
    label: "呈贡 Campus (Chenggong)",
    apartments: {
      ziyuan: { label: "梓苑 Ziyuan", buildings: [1, 2, 3, 4] },
      nanyuan: { label: "楠苑 Nanyuan", buildings: [1, 2, 3, 4, 5] },
      qiuyuan: { label: "楸苑 Qiuyuan", buildings: [1, 2, 3, 4, 5, 6, 7, 8] },
      huayuan: { label: "桦苑 Huayuan", buildings: [1, 2, 3, 4] },
      guiyuan: { label: "桂苑 Guiyuan", buildings: [1, 2] },
    },
  },
};

const AREA_TYPES = [
  { value: "dormitory", label: "Dormitory" },
  { value: "classroom", label: "Classroom" },
  { value: "office", label: "Office" },
  { value: "laboratory", label: "Laboratory" },
  { value: "public", label: "Public area" },
];

const EMPTY_FORM = {
  title: "",
  description: "",
  campus: "",
  apartment: "",
  building_no: "",
  room: "",
  area_type: "dormitory",
};

export default function ReportForm() {
  const [form, setForm] = useState(EMPTY_FORM);
  const [submitting, setSubmitting] = useState(false);
  const [checking, setChecking] = useState(false);
  const [error, setError] = useState("");
  const [created, setCreated] = useState(null);
  const [duplicates, setDuplicates] = useState(null);

  const handleChange = (e) => {
    const { name, value } = e.target;
    setForm((prev) => ({ ...prev, [name]: value }));
  };

  const handleCampusChange = (e) => {
    setForm((prev) => ({ ...prev, campus: e.target.value, apartment: "", building_no: "" }));
  };

  const handleApartmentChange = (e) => {
    setForm((prev) => ({ ...prev, apartment: e.target.value, building_no: "" }));
  };

  const getApartmentOptions = () => {
    if (!form.campus || !LOCATION_TREE[form.campus]) return [];
    return Object.entries(LOCATION_TREE[form.campus].apartments);
  };

  const getBuildingOptions = () => {
    if (!form.campus || !form.apartment) return [];
    return LOCATION_TREE[form.campus].apartments[form.apartment]?.buildings || [];
  };

  const buildPayload = () => ({
    title: form.title.trim(),
    description: form.description.trim(),
    campus: form.campus,
    area_type: form.area_type,
    apartment: form.apartment || null,
    building_no: form.building_no ? Number(form.building_no) : null,
    room: form.room.trim(),
  });

  const submitTicket = async (payload) => {
    setSubmitting(true);
    setError("");
    try {
      const ticket = await api.createTicket(payload);
      setCreated(ticket);
      setDuplicates(null);
      setForm(EMPTY_FORM);
    } catch (err) {
      setError(err.message);
    } finally {
      setSubmitting(false);
    }
  };

  // Step 1: check for near duplicates, then submit.
  const handleSubmit = async (e) => {
    e.preventDefault();
    setError("");
    setCreated(null);
    setDuplicates(null);

    const payload = buildPayload();

    if (payload.title.length < 3 || payload.title.length > 150 || payload.description.length < 5 || !payload.room) {
      setError("Enter a title (3–150 characters), a description (at least 5 characters) and a room.");
      return;
    }

    setChecking(true);
    try {
      const found = await api.findDuplicates({
        text: `${payload.title} ${payload.description}`,
        campus: payload.campus,
        apartment: payload.apartment,
        buildingNo: payload.building_no,
      });
      const list = found?.duplicates || [];
      if (found?.count > 0 || list.length > 0) {
        setDuplicates(list);
        return; // wait for the user to confirm
      }
      await submitTicket(payload);
    } catch (err) {
      // A failing duplicate check must never block reporting a real issue.
      console.warn("duplicate check failed:", err.message);
      await submitTicket(payload);
    } finally {
      setChecking(false);
    }
  };

  const busy = submitting || checking;

  return (
    <div className="form-wrap">
      {duplicates !== null && (
        <div className="alert warning">
          <strong>Possible duplicate detected</strong>
          <p className="dup-hint">
            A similar issue from the same campus already exists. Check it before adding
            another report.
          </p>
          <ul className="dup-list">
            {duplicates.map((item) => (
              <li key={item.id}>
                <strong>#{item.id}</strong> {item.title}
                <span className="similarity">
                  {(item.similarity * 100).toFixed(0)}% match
                </span>
                <div className="dup-desc">{item.description}</div>
              </li>
            ))}
          </ul>
          <div className="dup-actions">
            <button type="button" onClick={() => submitTicket(buildPayload())} disabled={busy}>
              Submit anyway
            </button>
            <button type="button" className="ghost" onClick={() => setDuplicates(null)}>
              Cancel
            </button>
          </div>
        </div>
      )}

      {created && (
        <div className="alert success">
          <strong>Report #{created.id} submitted</strong>
          <p>
            AI classification: {created.main_category} / {created.sub_category} · priority{" "}
            <strong>{(created.priority || "medium").toUpperCase()}</strong>
          </p>
          {created.summary && <p className="dup-desc">Summary: {created.summary}</p>}
        </div>
      )}

      {error && <div className="alert warning">{error}</div>}

      <form onSubmit={handleSubmit}>
        <label>Title</label>
        <input name="title" value={form.title} onChange={handleChange} required />

        <label>Description</label>
        <textarea
          name="description"
          value={form.description}
          onChange={handleChange}
          rows={4}
          required
        />

        <label>Area type</label>
        <select name="area_type" value={form.area_type} onChange={handleChange}>
          {AREA_TYPES.map((item) => (
            <option key={item.value} value={item.value}>
              {item.label}
            </option>
          ))}
        </select>

        <label>Campus</label>
        <select value={form.campus} onChange={handleCampusChange} required>
          <option value="">Select campus</option>
          {Object.entries(LOCATION_TREE).map(([key, item]) => (
            <option key={key} value={key}>
              {item.label}
            </option>
          ))}
        </select>

        <label>Apartment</label>
        <select value={form.apartment} onChange={handleApartmentChange} disabled={!form.campus}>
          <option value="">Select apartment</option>
          {getApartmentOptions().map(([key, apt]) => (
            <option key={key} value={key}>
              {apt.label}
            </option>
          ))}
        </select>

        <label>Building No.</label>
        <select
          name="building_no"
          value={form.building_no}
          onChange={handleChange}
          disabled={!form.apartment}
        >
          <option value="">Select building</option>
          {getBuildingOptions().map((num) => (
            <option key={num} value={num}>
              {num}
            </option>
          ))}
        </select>

        <label>Room</label>
        <input
          name="room"
          value={form.room}
          onChange={handleChange}
          placeholder="e.g. c209"
          required
        />

        <button type="submit" disabled={busy}>
          {checking ? "Checking duplicates..." : submitting ? "Submitting..." : "Submit Report"}
        </button>
      </form>
    </div>
  );
}
