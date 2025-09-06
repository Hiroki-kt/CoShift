"use client";

import { useState } from "react";
import { useForm } from "react-hook-form";
import { zodResolver } from "@hookform/resolvers/zod";
import { z } from "zod";
import toast from "react-hot-toast";

const constraintSchema = z.object({
  freeText: z.string().min(1, "Please enter constraints"),
});

type ConstraintFormData = z.infer<typeof constraintSchema>;

interface ConstraintEditorProps {
  onConstraintsParsed: (dsl: any) => void;
}

export default function ConstraintEditor({
  onConstraintsParsed,
}: ConstraintEditorProps) {
  const [isLoading, setIsLoading] = useState(false);
  const [parsedDsl, setParsedDsl] = useState<any>(null);
  const [warnings, setWarnings] = useState<string[]>([]);
  const [errors, setErrors] = useState<string[]>([]);

  const {
    register,
    handleSubmit,
    formState: { errors: formErrors },
    reset,
  } = useForm<ConstraintFormData>({
    resolver: zodResolver(constraintSchema),
  });

  const onSubmit = async (data: ConstraintFormData) => {
    setIsLoading(true);
    setWarnings([]);
    setErrors([]);

    try {
      const response = await fetch(
        `${process.env.NEXT_PUBLIC_API_URL}/api/constraints/parse`,
        {
          method: "POST",
          headers: {
            "Content-Type": "application/json",
          },
          body: JSON.stringify({
            free_text: data.freeText,
            unit_id: "550e8400-e29b-41d4-a716-446655440001", // ICU Ward
          }),
        }
      );

      if (!response.ok) {
        throw new Error("Failed to parse constraints");
      }

      const result = await response.json();
      setParsedDsl(result.dsl);
      setWarnings(result.warnings || []);
      setErrors(result.errors || []);

      if (result.errors && result.errors.length > 0) {
        toast.error("Failed to parse some constraints");
      } else {
        toast.success("Constraints parsed successfully");
        onConstraintsParsed(result.dsl);
      }
    } catch (error) {
      console.error("Error parsing constraints:", error);
      toast.error("Failed to parse constraints");
      setErrors(["Failed to parse constraints. Please try again."]);
    } finally {
      setIsLoading(false);
    }
  };

  const exampleConstraints = [
    "夜勤は最低3名必要",
    "連続夜勤は禁止",
    "週5回まで",
    "e3とe7は日勤希望",
    "e2とe5は一緒にしない",
  ];

  return (
    <div className="card p-6">
      <h2 className="text-lg font-semibold text-gray-900 mb-4">
        Constraint Editor
      </h2>

      <form onSubmit={handleSubmit(onSubmit)} className="space-y-4">
        <div>
          <label
            htmlFor="freeText"
            className="block text-sm font-medium text-gray-700 mb-2"
          >
            Enter constraints in natural language:
          </label>
          <textarea
            {...register("freeText")}
            id="freeText"
            rows={4}
            className="input w-full"
            placeholder="e.g., 夜勤は最低3名必要、連続夜勤は禁止、週5回まで..."
          />
          {formErrors.freeText && (
            <p className="mt-1 text-sm text-error-600">
              {formErrors.freeText.message}
            </p>
          )}
        </div>

        <div className="flex items-center justify-between">
          <div className="text-sm text-gray-500">
            Examples: {exampleConstraints.join(", ")}
          </div>
          <button
            type="submit"
            disabled={isLoading}
            className="btn btn-primary disabled:opacity-50"
          >
            {isLoading ? "Parsing..." : "Parse Constraints"}
          </button>
        </div>
      </form>

      {/* Parsed DSL Display */}
      {parsedDsl && (
        <div className="mt-6 space-y-4">
          <h3 className="text-md font-medium text-gray-900">
            Parsed Constraints (DSL)
          </h3>

          <div className="bg-gray-50 rounded-md p-4">
            <pre className="text-sm text-gray-700 whitespace-pre-wrap">
              {JSON.stringify(parsedDsl, null, 2)}
            </pre>
          </div>

          {/* Warnings */}
          {warnings.length > 0 && (
            <div className="space-y-2">
              <h4 className="text-sm font-medium text-warning-800">
                Warnings:
              </h4>
              <ul className="list-disc list-inside space-y-1">
                {warnings.map((warning, index) => (
                  <li key={index} className="text-sm text-warning-700">
                    {warning}
                  </li>
                ))}
              </ul>
            </div>
          )}

          {/* Errors */}
          {errors.length > 0 && (
            <div className="space-y-2">
              <h4 className="text-sm font-medium text-error-800">Errors:</h4>
              <ul className="list-disc list-inside space-y-1">
                {errors.map((error, index) => (
                  <li key={index} className="text-sm text-error-700">
                    {error}
                  </li>
                ))}
              </ul>
            </div>
          )}

          <div className="flex space-x-3">
            <button
              onClick={() => {
                setParsedDsl(null);
                setWarnings([]);
                setErrors([]);
                reset();
              }}
              className="btn btn-secondary"
            >
              Clear
            </button>
            <button
              onClick={() => onConstraintsParsed(parsedDsl)}
              className="btn btn-primary"
            >
              Generate Schedule
            </button>
          </div>
        </div>
      )}
    </div>
  );
}
