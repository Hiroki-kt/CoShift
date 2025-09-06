"use client";

import { LightBulbIcon, SparklesIcon } from "@heroicons/react/24/outline";

interface SuggestionPanelProps {
  suggestions: any[];
}

export default function SuggestionPanel({ suggestions }: SuggestionPanelProps) {
  const getSuggestionIcon = (type: string) => {
    switch (type) {
      case "constraint":
        return <LightBulbIcon className="h-5 w-5 text-blue-600" />;
      case "optimization":
        return <SparklesIcon className="h-5 w-5 text-purple-600" />;
      default:
        return <LightBulbIcon className="h-5 w-5 text-gray-600" />;
    }
  };

  const getSuggestionColor = (type: string) => {
    switch (type) {
      case "constraint":
        return "bg-blue-50 text-blue-800 border-blue-200";
      case "optimization":
        return "bg-purple-50 text-purple-800 border-purple-200";
      default:
        return "bg-gray-50 text-gray-800 border-gray-200";
    }
  };

  const getPriorityColor = (priority: string) => {
    switch (priority) {
      case "high":
        return "bg-error-100 text-error-800";
      case "medium":
        return "bg-warning-100 text-warning-800";
      case "low":
        return "bg-success-100 text-success-800";
      default:
        return "bg-gray-100 text-gray-800";
    }
  };

  return (
    <div className="card p-4">
      <div className="flex items-center justify-between mb-4">
        <h3 className="text-md font-semibold text-gray-900">Suggestions</h3>
        <div className="flex items-center space-x-2">
          {suggestions.length > 0 && (
            <span className="inline-flex items-center px-2 py-1 rounded-full text-xs font-medium bg-blue-100 text-blue-800">
              {suggestions.length} suggestions
            </span>
          )}
        </div>
      </div>

      {suggestions.length === 0 ? (
        <div className="text-center py-8">
          <div className="text-gray-400 mb-2">
            <LightBulbIcon className="mx-auto h-12 w-12" />
          </div>
          <p className="text-sm text-gray-500">No suggestions available</p>
          <p className="text-xs text-gray-400 mt-1">
            Make manual edits to see constraint suggestions
          </p>
        </div>
      ) : (
        <div className="space-y-3 max-h-96 overflow-y-auto">
          {suggestions.map((suggestion, index) => (
            <div
              key={index}
              className={`p-3 rounded-md border ${getSuggestionColor(
                suggestion.type || "constraint"
              )}`}
            >
              <div className="flex items-start space-x-3">
                {getSuggestionIcon(suggestion.type || "constraint")}
                <div className="flex-1 min-w-0">
                  <div className="flex items-center justify-between mb-2">
                    <p className="text-sm font-medium">
                      {suggestion.name || "New Constraint"}
                    </p>
                    {suggestion.priority && (
                      <span
                        className={`inline-flex items-center px-2 py-1 rounded-full text-xs font-medium ${getPriorityColor(
                          suggestion.priority
                        )}`}
                      >
                        {suggestion.priority}
                      </span>
                    )}
                  </div>

                  {suggestion.explanation && (
                    <p className="text-sm mb-2">{suggestion.explanation}</p>
                  )}

                  {suggestion.description && (
                    <p className="text-sm mb-2">{suggestion.description}</p>
                  )}

                  {suggestion.params && (
                    <div className="mt-2 text-xs">
                      <p className="font-medium mb-1">Parameters:</p>
                      <div className="bg-white bg-opacity-50 rounded p-2">
                        <pre className="whitespace-pre-wrap">
                          {JSON.stringify(suggestion.params, null, 2)}
                        </pre>
                      </div>
                    </div>
                  )}

                  {suggestion.confidence && (
                    <div className="mt-2 flex items-center space-x-2">
                      <span className="text-xs text-gray-600">Confidence:</span>
                      <div className="flex-1 bg-white bg-opacity-50 rounded-full h-2">
                        <div
                          className="bg-blue-600 h-2 rounded-full"
                          style={{ width: `${suggestion.confidence * 100}%` }}
                        ></div>
                      </div>
                      <span className="text-xs text-gray-600">
                        {Math.round(suggestion.confidence * 100)}%
                      </span>
                    </div>
                  )}
                </div>
              </div>

              <div className="mt-3 flex space-x-2">
                <button className="text-xs px-2 py-1 bg-white bg-opacity-50 rounded hover:bg-opacity-75 transition-colors">
                  Apply
                </button>
                <button className="text-xs px-2 py-1 bg-white bg-opacity-50 rounded hover:bg-opacity-75 transition-colors">
                  Dismiss
                </button>
              </div>
            </div>
          ))}
        </div>
      )}

      {suggestions.length > 0 && (
        <div className="mt-4 pt-4 border-t border-gray-200">
          <div className="flex items-center justify-between text-sm">
            <span className="text-gray-600">Based on your manual edits</span>
            <button className="text-primary-600 hover:text-primary-700 font-medium">
              View all suggestions
            </button>
          </div>
        </div>
      )}
    </div>
  );
}
