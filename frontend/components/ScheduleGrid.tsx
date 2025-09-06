"use client";

import { useState, useEffect } from "react";
import { DragDropContext, Droppable, Draggable } from "react-beautiful-dnd";
import { format, addDays, startOfWeek, endOfWeek } from "date-fns";
import toast from "react-hot-toast";

interface ScheduleGridProps {
  draftId: string | null;
  onDraftCreated: (draftId: string) => void;
  onViolationsChange: (violations: any[]) => void;
  onSuggestionsChange: (suggestions: any[]) => void;
}

interface Employee {
  id: string;
  name: string;
  role: string;
}

interface ShiftType {
  id: string;
  code: string;
  name: string;
  start_time: string;
  end_time: string;
}

interface Assignment {
  id: string;
  date: string;
  shift_type_id: string;
  employee_id: string;
  source: string;
  score: number;
}

export default function ScheduleGrid({
  draftId,
  onDraftCreated,
  onViolationsChange,
  onSuggestionsChange,
}: ScheduleGridProps) {
  const [employees, setEmployees] = useState<Employee[]>([]);
  const [shiftTypes, setShiftTypes] = useState<ShiftType[]>([]);
  const [assignments, setAssignments] = useState<Assignment[]>([]);
  const [isLoading, setIsLoading] = useState(false);
  const [isGenerating, setIsGenerating] = useState(false);

  // Generate week dates (Monday to Sunday)
  const today = new Date();
  const weekStart = startOfWeek(today, { weekStartsOn: 1 });
  const weekDates = Array.from({ length: 7 }, (_, i) => addDays(weekStart, i));

  useEffect(() => {
    loadEmployees();
    loadShiftTypes();
    if (draftId) {
      loadSchedule();
    }
  }, [draftId]);

  const loadEmployees = async () => {
    // Mock data for now
    setEmployees([
      { id: "e1", name: "Alice Johnson", role: "Nurse" },
      { id: "e2", name: "Bob Smith", role: "Nurse" },
      { id: "e3", name: "Carol Davis", role: "Nurse" },
      { id: "e4", name: "David Wilson", role: "Nurse" },
      { id: "e5", name: "Eve Brown", role: "Nurse" },
    ]);
  };

  const loadShiftTypes = async () => {
    // Mock data for now
    setShiftTypes([
      {
        id: "s1",
        code: "D",
        name: "Day",
        start_time: "08:00",
        end_time: "16:00",
      },
      {
        id: "s2",
        code: "E",
        name: "Evening",
        start_time: "16:00",
        end_time: "00:00",
      },
      {
        id: "s3",
        code: "N",
        name: "Night",
        start_time: "00:00",
        end_time: "08:00",
      },
    ]);
  };

  const loadSchedule = async () => {
    if (!draftId) return;

    setIsLoading(true);
    try {
      const response = await fetch(
        `${process.env.NEXT_PUBLIC_API_URL}/api/schedules/${draftId}`
      );
      if (response.ok) {
        const data = await response.json();
        setAssignments(data.assignments || []);
        onViolationsChange(data.violations || []);
      }
    } catch (error) {
      console.error("Error loading schedule:", error);
    } finally {
      setIsLoading(false);
    }
  };

  const generateSchedule = async () => {
    setIsGenerating(true);
    try {
      const response = await fetch(
        `${process.env.NEXT_PUBLIC_API_URL}/api/solver/solve`,
        {
          method: "POST",
          headers: {
            "Content-Type": "application/json",
          },
          body: JSON.stringify({
            unit_id: "550e8400-e29b-41d4-a716-446655440001",
            horizon: {
              start: format(weekStart, "yyyy-MM-dd"),
              end: format(endOfWeek(today, { weekStartsOn: 1 }), "yyyy-MM-dd"),
            },
          }),
        }
      );

      if (!response.ok) {
        throw new Error("Failed to generate schedule");
      }

      const result = await response.json();
      onDraftCreated(result.job_id);
      toast.success("Schedule generation started");
    } catch (error) {
      console.error("Error generating schedule:", error);
      toast.error("Failed to generate schedule");
    } finally {
      setIsGenerating(false);
    }
  };

  const getAssignment = (employeeId: string, date: string) => {
    return assignments.find(
      (a) => a.employee_id === employeeId && a.date === date
    );
  };

  const getShiftType = (shiftTypeId: string) => {
    return shiftTypes.find((st) => st.id === shiftTypeId);
  };

  const onDragEnd = async (result: any) => {
    if (!result.destination) return;

    const { source, destination, draggableId } = result;
    const [employeeId, date] = source.droppableId.split("-");
    const newShiftTypeId = destination.droppableId;

    // Update local state optimistically
    const newAssignments = assignments.filter(
      (a) => !(a.employee_id === employeeId && a.date === date)
    );

    if (newShiftTypeId !== "unassigned") {
      newAssignments.push({
        id: `temp-${Date.now()}`,
        date,
        shift_type_id: newShiftTypeId,
        employee_id: employeeId,
        source: "manual",
        score: 0,
      });
    }

    setAssignments(newAssignments);

    // Send update to backend
    try {
      const response = await fetch(
        `${process.env.NEXT_PUBLIC_API_URL}/api/schedules/${draftId}/edit`,
        {
          method: "PATCH",
          headers: {
            "Content-Type": "application/json",
          },
          body: JSON.stringify({
            changes: [
              {
                date,
                from: {
                  emp: employeeId,
                  shift:
                    getAssignment(employeeId, date)?.shift_type_id ||
                    "unassigned",
                },
                to: { emp: employeeId, shift: newShiftTypeId },
              },
            ],
          }),
        }
      );

      if (response.ok) {
        const result = await response.json();
        onViolationsChange(result.violations || []);
        toast.success("Schedule updated");
      }
    } catch (error) {
      console.error("Error updating schedule:", error);
      toast.error("Failed to update schedule");
    }
  };

  if (isLoading) {
    return (
      <div className="card p-6">
        <div className="flex items-center justify-center h-64">
          <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-primary-600"></div>
        </div>
      </div>
    );
  }

  return (
    <div className="card p-6">
      <div className="flex items-center justify-between mb-6">
        <h2 className="text-lg font-semibold text-gray-900">Schedule Grid</h2>
        <div className="flex space-x-3">
          <button
            onClick={generateSchedule}
            disabled={isGenerating}
            className="btn btn-primary disabled:opacity-50"
          >
            {isGenerating ? "Generating..." : "Generate Schedule"}
          </button>
          {draftId && (
            <button
              onClick={() => {
                // TODO: Implement apply schedule
                toast.success("Schedule applied successfully");
              }}
              className="btn btn-success"
            >
              Apply Schedule
            </button>
          )}
        </div>
      </div>

      <DragDropContext onDragEnd={onDragEnd}>
        <div className="overflow-x-auto">
          <table className="min-w-full border-collapse">
            <thead>
              <tr>
                <th className="border border-gray-200 p-3 text-left font-medium text-gray-700">
                  Employee
                </th>
                {weekDates.map((date) => (
                  <th
                    key={date.toISOString()}
                    className="border border-gray-200 p-3 text-center font-medium text-gray-700"
                  >
                    <div>{format(date, "EEE")}</div>
                    <div className="text-sm text-gray-500">
                      {format(date, "MM/dd")}
                    </div>
                  </th>
                ))}
              </tr>
            </thead>
            <tbody>
              {employees.map((employee) => (
                <tr key={employee.id}>
                  <td className="border border-gray-200 p-3 font-medium text-gray-900">
                    {employee.name}
                  </td>
                  {weekDates.map((date) => {
                    const dateStr = format(date, "yyyy-MM-dd");
                    const assignment = getAssignment(employee.id, dateStr);
                    const shiftType = assignment
                      ? getShiftType(assignment.shift_type_id)
                      : null;

                    return (
                      <td
                        key={`${employee.id}-${dateStr}`}
                        className="border border-gray-200 p-1"
                      >
                        <Droppable droppableId={`${employee.id}-${dateStr}`}>
                          {(provided, snapshot) => (
                            <div
                              ref={provided.innerRef}
                              {...provided.droppableProps}
                              className={`min-h-[60px] p-2 rounded ${
                                snapshot.isDraggingOver
                                  ? "bg-blue-50"
                                  : "bg-gray-50"
                              }`}
                            >
                              {assignment && shiftType ? (
                                <Draggable
                                  draggableId={`${assignment.id}`}
                                  index={0}
                                >
                                  {(provided, snapshot) => (
                                    <div
                                      ref={provided.innerRef}
                                      {...provided.draggableProps}
                                      {...provided.dragHandleProps}
                                      className={`shift-cell shift-${shiftType.code.toLowerCase()} ${
                                        snapshot.isDragging ? "opacity-50" : ""
                                      }`}
                                    >
                                      {shiftType.code}
                                    </div>
                                  )}
                                </Draggable>
                              ) : (
                                <div className="text-gray-400 text-sm text-center py-2">
                                  -
                                </div>
                              )}
                              {provided.placeholder}
                            </div>
                          )}
                        </Droppable>
                      </td>
                    );
                  })}
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </DragDropContext>

      {/* Shift Type Legend */}
      <div className="mt-6 flex items-center space-x-4">
        <span className="text-sm font-medium text-gray-700">Legend:</span>
        {shiftTypes.map((shiftType) => (
          <div key={shiftType.id} className="flex items-center space-x-2">
            <div
              className={`shift-cell shift-${shiftType.code.toLowerCase()} w-8 h-8`}
            >
              {shiftType.code}
            </div>
            <span className="text-sm text-gray-600">{shiftType.name}</span>
          </div>
        ))}
      </div>
    </div>
  );
}
