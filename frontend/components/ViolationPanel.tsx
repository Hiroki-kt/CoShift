"use client";

import {
  ExclamationTriangleIcon,
  ExclamationCircleIcon,
  InformationCircleIcon,
} from "@heroicons/react/24/outline";

interface ViolationPanelProps {
  violations: any[];
}

export default function ViolationPanel({ violations }: ViolationPanelProps) {
  const getSeverityIcon = (severity: string) => {
    switch (severity) {
      case "error":
        return <ExclamationCircleIcon className="h-5 w-5 text-error-600" />;
      case "warning":
        return <ExclamationTriangleIcon className="h-5 w-5 text-warning-600" />;
      case "info":
        return <InformationCircleIcon className="h-5 w-5 text-blue-600" />;
      default:
        return <InformationCircleIcon className="h-5 w-5 text-gray-600" />;
    }
  };

  const getSeverityColor = (severity: string) => {
    switch (severity) {
      case "error":
        return "violation-error";
      case "warning":
        return "violation-warning";
      case "info":
        return "violation-info";
      default:
        return "bg-gray-50 text-gray-800 border-gray-200";
    }
  };

  const getSeverityLabel = (severity: string) => {
    switch (severity) {
      case "error":
        return "Error";
      case "warning":
        return "Warning";
      case "info":
        return "Info";
      default:
        return "Unknown";
    }
  };

  const errorCount = violations.filter((v) => v.severity === "error").length;
  const warningCount = violations.filter(
    (v) => v.severity === "warning"
  ).length;
  const infoCount = violations.filter((v) => v.severity === "info").length;

  return (
    <div className="card p-4">
      <div className="flex items-center justify-between mb-4">
        <h3 className="text-md font-semibold text-gray-900">Violations</h3>
        <div className="flex items-center space-x-2">
          {errorCount > 0 && (
            <span className="inline-flex items-center px-2 py-1 rounded-full text-xs font-medium bg-error-100 text-error-800">
              {errorCount} errors
            </span>
          )}
          {warningCount > 0 && (
            <span className="inline-flex items-center px-2 py-1 rounded-full text-xs font-medium bg-warning-100 text-warning-800">
              {warningCount} warnings
            </span>
          )}
          {infoCount > 0 && (
            <span className="inline-flex items-center px-2 py-1 rounded-full text-xs font-medium bg-blue-100 text-blue-800">
              {infoCount} info
            </span>
          )}
        </div>
      </div>

      {violations.length === 0 ? (
        <div className="text-center py-8">
          <div className="text-gray-400 mb-2">
            <svg
              className="mx-auto h-12 w-12"
              fill="none"
              viewBox="0 0 24 24"
              stroke="currentColor"
            >
              <path
                strokeLinecap="round"
                strokeLinejoin="round"
                strokeWidth={2}
                d="M9 12l2 2 4-4m6 2a9 9 0 11-18 0 9 9 0 0118 0z"
              />
            </svg>
          </div>
          <p className="text-sm text-gray-500">No violations found</p>
        </div>
      ) : (
        <div className="space-y-3 max-h-96 overflow-y-auto">
          {violations.map((violation, index) => (
            <div
              key={index}
              className={`p-3 rounded-md border ${getSeverityColor(
                violation.severity
              )}`}
            >
              <div className="flex items-start space-x-3">
                {getSeverityIcon(violation.severity)}
                <div className="flex-1 min-w-0">
                  <div className="flex items-center justify-between">
                    <p className="text-sm font-medium">
                      {getSeverityLabel(violation.severity)}
                    </p>
                    <span className="text-xs text-gray-500">
                      {violation.rule_id
                        ? `Rule: ${violation.rule_id.slice(-8)}`
                        : ""}
                    </span>
                  </div>

                  {violation.details && (
                    <div className="mt-2 text-sm">
                      {violation.details.date && (
                        <p>
                          <span className="font-medium">Date:</span>{" "}
                          {violation.details.date}
                        </p>
                      )}
                      {violation.details.employee_id && (
                        <p>
                          <span className="font-medium">Employee:</span>{" "}
                          {violation.details.employee_id}
                        </p>
                      )}
                      {violation.details.shift_type && (
                        <p>
                          <span className="font-medium">Shift:</span>{" "}
                          {violation.details.shift_type}
                        </p>
                      )}
                      {violation.details.required &&
                        violation.details.assigned && (
                          <p>
                            <span className="font-medium">Staffing:</span>{" "}
                            {violation.details.assigned}/
                            {violation.details.required}
                          </p>
                        )}
                      {violation.details.consecutive_count &&
                        violation.details.max_allowed && (
                          <p>
                            <span className="font-medium">Consecutive:</span>{" "}
                            {violation.details.consecutive_count}/
                            {violation.details.max_allowed}
                          </p>
                        )}
                      {violation.details.assigned_shifts &&
                        violation.details.max_allowed && (
                          <p>
                            <span className="font-medium">Weekly shifts:</span>{" "}
                            {violation.details.assigned_shifts}/
                            {violation.details.max_allowed}
                          </p>
                        )}
                    </div>
                  )}
                </div>
              </div>
            </div>
          ))}
        </div>
      )}

      {violations.length > 0 && (
        <div className="mt-4 pt-4 border-t border-gray-200">
          <div className="flex items-center justify-between text-sm">
            <span className="text-gray-600">
              Total: {violations.length} violations
            </span>
            {errorCount === 0 && (
              <span className="text-success-600 font-medium">
                Schedule is valid
              </span>
            )}
          </div>
        </div>
      )}
    </div>
  );
}
