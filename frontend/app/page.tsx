"use client";

import { useState } from "react";
import ConstraintEditor from "@/components/ConstraintEditor";
import ScheduleGrid from "@/components/ScheduleGrid";
import ViolationPanel from "@/components/ViolationPanel";
import SuggestionPanel from "@/components/SuggestionPanel";

export default function Home() {
  const [activeTab, setActiveTab] = useState<"constraints" | "schedule">(
    "constraints"
  );
  const [currentDraftId, setCurrentDraftId] = useState<string | null>(null);
  const [violations, setViolations] = useState<any[]>([]);
  const [suggestions, setSuggestions] = useState<any[]>([]);

  return (
    <div className="space-y-6">
      {/* Tab Navigation */}
      <div className="border-b border-gray-200">
        <nav className="-mb-px flex space-x-8">
          <button
            onClick={() => setActiveTab("constraints")}
            className={`py-2 px-1 border-b-2 font-medium text-sm ${
              activeTab === "constraints"
                ? "border-primary-500 text-primary-600"
                : "border-transparent text-gray-500 hover:text-gray-700 hover:border-gray-300"
            }`}
          >
            Constraints
          </button>
          <button
            onClick={() => setActiveTab("schedule")}
            className={`py-2 px-1 border-b-2 font-medium text-sm ${
              activeTab === "schedule"
                ? "border-primary-500 text-primary-600"
                : "border-transparent text-gray-500 hover:text-gray-700 hover:border-gray-300"
            }`}
          >
            Schedule
          </button>
        </nav>
      </div>

      {/* Main Content */}
      <div className="grid grid-cols-1 lg:grid-cols-4 gap-6">
        {/* Left Panel - Main Content */}
        <div className="lg:col-span-3 space-y-6">
          {activeTab === "constraints" && (
            <ConstraintEditor
              onConstraintsParsed={(dsl) => {
                console.log("Constraints parsed:", dsl);
                setActiveTab("schedule");
              }}
            />
          )}

          {activeTab === "schedule" && (
            <ScheduleGrid
              draftId={currentDraftId}
              onDraftCreated={setCurrentDraftId}
              onViolationsChange={setViolations}
              onSuggestionsChange={setSuggestions}
            />
          )}
        </div>

        {/* Right Panel - Violations and Suggestions */}
        <div className="space-y-6">
          <ViolationPanel violations={violations} />
          <SuggestionPanel suggestions={suggestions} />
        </div>
      </div>
    </div>
  );
}
