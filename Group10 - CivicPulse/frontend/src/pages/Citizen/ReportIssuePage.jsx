import { useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { ArrowLeft, FileText, Upload, Loader2, AlertTriangle, Cpu, X } from "lucide-react";

import AppBackground      from "../../components/AppBackground";
import Card               from "../../components/Card";
import GradientButton     from "../../components/GradientButton";
import UrgencySelector    from "../../components/UrgencySelector";
import LocationPicker     from "../../components/LocationPicker";
import ImageUploadZone    from "../../components/ImageUploadZone";

import { submitIssue }    from "../../services/issueService";

// ── Initial form state ────────────────────────────────────────────────────────
const EMPTY = {
  description:   "",
  urgency:       "Medium",
  location:      { label: "", lat: null, lng: null },
  image:         null,   // File object → sent to backend
  imagePreview:  null,   // Data URL   → shown in ImageUploadZone only
};

// ── Helpers ───────────────────────────────────────────────────────────────────
function FieldLabel({ children, required }) {
  return (
    <label className="block text-slate-300 text-sm mb-2 font-medium">
      {children}
      {required && <span className="text-blue-400 ml-1">*</span>}
    </label>
  );
}

function FieldError({ msg }) {
  if (!msg) return null;
  return (
    <p className="text-red-400 text-xs mt-1.5 flex items-center gap-1">
      <AlertTriangle size={11} />{msg}
    </p>
  );
}

// ── AI Prediction Result Card ────────────────────────────────────────────────
function PredictionResultCard({ result, onDismiss }) {
  if (!result) return null;

  const urgencyColor = {
    High:   "text-rose-400    bg-rose-500/10    border-rose-500/25",
    Medium: "text-yellow-400  bg-yellow-500/10  border-yellow-500/25",
    Low:    "text-emerald-400 bg-emerald-500/10 border-emerald-500/25",
  }[result.urgency] ?? "text-slate-400 bg-slate-800 border-slate-700";

  return (
    <div className="mt-5 rounded-2xl border border-violet-500/25 bg-violet-500/5 p-5 animate-fadeIn">
      <div className="flex items-center justify-between mb-4">
        <div className="flex items-center gap-2">
          <div className="p-1.5 rounded-lg bg-violet-500/15 border border-violet-500/25">
            <Cpu size={14} className="text-violet-400" />
          </div>
          <span className="text-sm font-semibold text-violet-300">
            AI Classification Result
          </span>
        </div>
        <button
          onClick={onDismiss}
          className="p-1 rounded-lg text-slate-500 hover:text-slate-300 hover:bg-slate-800 transition-colors"
        >
          <X size={14} />
        </button>
      </div>

      <div className="flex flex-wrap gap-3 mb-4">
        <div className="flex flex-col gap-1">
          <span className="text-[10px] text-slate-500 uppercase tracking-widest">Department</span>
          <span className="text-xs font-medium text-white bg-slate-800 border border-slate-700 px-3 py-1.5 rounded-lg">
            {result.department}
          </span>
        </div>
        <div className="flex flex-col gap-1">
          <span className="text-[10px] text-slate-500 uppercase tracking-widest">Urgency</span>
          <span className={`text-xs font-medium px-3 py-1.5 rounded-lg border ${urgencyColor}`}>
            {result.urgency}
          </span>
        </div>
        <div className="flex flex-col gap-1">
          <span className="text-[10px] text-slate-500 uppercase tracking-widest">Classified by</span>
          <span className="text-xs font-medium text-violet-300 bg-violet-500/10 border border-violet-500/20 px-3 py-1.5 rounded-lg">
            {result.used_image ? "CNN + NLP" : "NLP model"}
          </span>
        </div>
      </div>

      <p className="text-xs text-slate-500 leading-relaxed">
        Your issue has been automatically routed to the{" "}
        <span className="text-slate-300 font-medium">{result.department}</span> department.
        The assigned team will review and action it shortly.
      </p>
    </div>
  );
}

// ── Page ─────────────────────────────────────────────────────────────────────
export default function ReportIssuePage() {
  const navigate = useNavigate();

  const [form,       setForm]       = useState(EMPTY);
  const [errors,     setErrors]     = useState({});
  const [submitting, setSubmitting] = useState(false);
  const [apiError,   setApiError]   = useState("");
  const [predictionResult, setPredictionResult] = useState(null);

  // ── Field setters ─────────────────────────────────────────────────────────
  const setField = (key, value) => {
    setForm((prev) => ({ ...prev, [key]: value }));
    setErrors((prev) => ({ ...prev, [key]: "" }));
  };

  // Image: FileReader runs here so the File object and its preview
  // are both available at the top level without ImageUploadZone needing state.
  const handleImage = (file) => {
    const reader = new FileReader();
    reader.onloadend = () =>
      setForm((prev) => ({ ...prev, image: file, imagePreview: reader.result }));
    reader.readAsDataURL(file);
    setErrors((prev) => ({ ...prev, image: "" }));
  };

  const removeImage = () =>
    setForm((prev) => ({ ...prev, image: null, imagePreview: null }));

  // ── Validation ────────────────────────────────────────────────────────────
  const validate = () => {
    const e = {};
    if (!form.description.trim())
      e.description = "Please describe the civic issue.";
    else if (form.description.trim().length < 20)
      e.description = "Description should be at least 20 characters.";
    if (!form.location.label.trim())
      e.location = "Location is required. Use GPS or type an address.";
    return e;
  };

  // ── Submit ────────────────────────────────────────────────────────────────
  const handleSubmit = async (e) => {
    e.preventDefault();
    setApiError("");
    setPredictionResult(null); // Clear old AI results

    const errs = validate();
    if (Object.keys(errs).length) { setErrors(errs); return; }

    setSubmitting(true);
    try {
      const response = await submitIssue({
        description:   form.description,
        urgency:       form.urgency,
        locationLabel: form.location.label,
        lat:           form.location.lat,
        lng:           form.location.lng,
        image:         form.image,
      });

      // Check if backend returned ML classification data
      const ml = response.data?.ml_predictions;
      if (ml?.department) {
        setPredictionResult({
          department: ml.department,
          urgency:    ml.urgency,
          used_image: ml.used_image ?? !!form.image,
        });
        // Keep user on page to see AI result, form is cleared
        setForm(EMPTY);
      } else {
        // No ML data returned — navigate to feed
        navigate("/citizen-feedpage");
      }

    } catch (err) {
      setApiError(err.response?.data?.detail ?? "Submission failed. Please try again.");
    } finally {
      setSubmitting(false);
    }
  };

  // ── Render ────────────────────────────────────────────────────────────────
  return (
    <AppBackground>
      <div className="flex items-start justify-center min-h-screen px-6 py-12">
        <div className="w-full max-w-xl animate-fade-in-up">
          <Card>

            {/* Header — mirrors Register.jsx exactly */}
            <div className="text-center mb-8">
              <div className="inline-flex items-center justify-center w-14 h-14 rounded-xl bg-gradient-to-br from-blue-600 via-indigo-500 to-purple-600 mb-4">
                <FileText className="w-6 h-6 text-white" />
              </div>
              <h1 className="text-2xl font-bold text-white mb-1">Report a Civic Issue</h1>
              <p className="text-slate-400 text-sm">
                Your report is automatically routed to the right department.
              </p>
            </div>

            <form onSubmit={handleSubmit} className="space-y-6">

              {/* Description */}
              <div>
                <FieldLabel required>Issue Description</FieldLabel>
                <textarea
                  rows={4}
                  value={form.description}
                  onChange={(e) => setField("description", e.target.value)}
                  placeholder="Describe the issue — what it is, where exactly, and how long it's been there…"
                  className={`
                    w-full px-4 py-3 bg-slate-800/50 resize-none text-sm leading-relaxed
                    border ${errors.description ? "border-red-500" : "border-slate-700"}
                    rounded-xl text-white placeholder-slate-500
                    focus:outline-none focus:border-blue-500 focus:ring-1 focus:ring-blue-500 transition
                  `}
                />
                <div className="flex justify-between mt-1">
                  <FieldError msg={errors.description} />
                  <span className="text-xs text-slate-600 ml-auto">
                    {form.description.length} chars
                  </span>
                </div>
              </div>

              {/* Urgency */}
              <div>
                <FieldLabel>Urgency Level</FieldLabel>
                <UrgencySelector
                  value={form.urgency}
                  onChange={(v) => setField("urgency", v)}
                />
              </div>

              {/* Location */}
              <div>
                <FieldLabel required>Location</FieldLabel>
                <LocationPicker
                  value={form.location}
                  onChange={(v) => setField("location", v)}
                  error={errors.location}
                />
                <FieldError msg={errors.location} />
              </div>

              {/* Image */}
              <div>
                <FieldLabel>Attach Photo</FieldLabel>
                <ImageUploadZone
                  preview={form.imagePreview}
                  onFile={handleImage}
                  onRemove={removeImage}
                />
              </div>

              {/* API-level error */}
              {apiError && (
                <p className="text-red-400 text-sm flex items-center gap-1.5">
                  <AlertTriangle size={14} />{apiError}
                </p>
              )}

              {/* Submit */}
              <GradientButton type="submit" variant="default" size="md" fullWidth disabled={submitting}>
                {submitting
                  ? <><Loader2 size={16} className="animate-spin" /> Submitting…</>
                  : <><Upload size={16} /> Submit Report</>
                }
              </GradientButton>
              {/* AI Classification Result */}
              <PredictionResultCard
                result={predictionResult}
                onDismiss={() => setPredictionResult(null)}
              />
            </form>

            {/* Back link — mirrors Register.jsx */}
            <div className="mt-6 text-center">
              <Link
                to="/citizen-feedpage"
                className="inline-flex items-center gap-2 text-sm text-slate-400 hover:text-white transition group"
              >
                <ArrowLeft className="w-4 h-4 group-hover:-translate-x-1 transition-transform" />
                Back to Feed
              </Link>
            </div>

          </Card>
        </div>
      </div>
    </AppBackground>
  );
}