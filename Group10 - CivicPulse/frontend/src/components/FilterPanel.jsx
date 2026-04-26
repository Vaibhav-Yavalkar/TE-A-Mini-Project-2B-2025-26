import { useState } from "react";

export default function FilterPanel({
  role,
  filters,
  setFilters,
  onApply,
  onClear,
}) {
  const departments = [
    "Road & Infrastructure",
    "Electricity",
    "Water Supply",
    "Sanitation",
    "Public Safety",
  ];

  const toggle = (key, value) => {
    setFilters((prev) => {
      const exists = prev[key].includes(value);
      return {
        ...prev,
        [key]: exists
          ? prev[key].filter((v) => v !== value)
          : [...prev[key], value],
      };
    });
  };

  return (
    <div className="absolute right-0 mt-3 w-[540px] bg-slate-900 border border-slate-800 rounded-2xl shadow-2xl p-6 z-50 backdrop-blur-xl">
      <div className="grid md:grid-cols-2 gap-8">

        {/* Sort */}
        <div>
          <h3 className="text-sm font-semibold text-slate-300 mb-3">
            Sort By
          </h3>
          {["Most Recent", "Most Upvoted", "Oldest"].map((option) => (
            <label key={option} className="block text-slate-400 mb-2 text-sm">
              <input
                type="radio"
                name="sortBy"
                value={option}
                checked={filters.sortBy === option}
                onChange={(e) =>
                  setFilters({ ...filters, sortBy: e.target.value })
                }
                className="mr-2"
              />
              {option}
            </label>
          ))}
        </div>

        {/* Status */}
        <div>
          <h3 className="text-sm font-semibold text-slate-300 mb-3">
            Status
          </h3>
          {["Pending", "In Progress", "Resolved"].map((status) => (
            <label key={status} className="block text-slate-400 mb-2 text-sm">
              <input
                type="checkbox"
                checked={filters.status.includes(status)}
                onChange={() => toggle("status", status)}
                className="mr-2"
              />
              {status}
            </label>
          ))}
        </div>

        {/* Urgency */}
        <div>
          <h3 className="text-sm font-semibold text-slate-300 mb-3">
            Urgency
          </h3>
          {["Low", "Medium", "High", "Critical"].map((level) => (
            <label key={level} className="block text-slate-400 mb-2 text-sm">
              <input
                type="checkbox"
                checked={filters.urgency.includes(level)}
                onChange={() => toggle("urgency", level)}
                className="mr-2"
              />
              {level}
            </label>
          ))}
        </div>

        {/* Department */}
        {role !== "authority" && (
          <div>
            <h3 className="text-sm font-semibold text-slate-300 mb-3">
              Department
            </h3>
            {departments.map((dept) => (
              <label key={dept} className="block text-slate-400 mb-2 text-sm">
                <input
                  type="checkbox"
                  checked={filters.department.includes(dept)}
                  onChange={() => toggle("department", dept)}
                  className="mr-2"
                />
                {dept}
              </label>
            ))}
          </div>
        )}
      </div>

      <div className="flex justify-between mt-6">
        <button
          onClick={onClear}
          className="text-sm text-slate-400 hover:text-white"
        >
          Clear
        </button>
        <button
          onClick={onApply}
          className="px-4 py-2 bg-blue-600 hover:bg-blue-700 rounded-xl text-sm"
        >
          Apply
        </button>
      </div>
    </div>
  );
}