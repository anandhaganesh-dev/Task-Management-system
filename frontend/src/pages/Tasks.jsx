import { useEffect, useState, useContext } from "react";
import API from "../api/axios";
import { AuthContext } from "../context/AuthContext";

const Tasks = () => {
    const [tasks, setTasks] = useState([]);
    const { token } = useContext(AuthContext);

    const [title, setTitle] = useState("");
    const [description, setDescription] = useState("");
    const [managerId, setManagerId] = useState("");
    const [users, setUsers] = useState([]);
    const [teams, setTeams] = useState([]);
    const [deadline, setDeadline] = useState("");

    // ✅ PER TASK STATE
    const [taskSelections, setTaskSelections] = useState({});

    const transitions = {
        Created: ["Assigned"],
        Assigned: ["InProgress"],
        InProgress: ["Completed", "Assigned"],
        Completed: ["Approved", "InProgress", "Assigned"],
        Approved: [],
    };

    const getUserById = (id) => users.find((u) => u.id === id);
    const getTeamById = (id) => teams.find((t) => t.id === id);

    // ✅ FETCH USERS
    const fetchUsers = async () => {
        try {
            const res = await API.get("/users", {
                headers: { Authorization: `Bearer ${token}` },
            });

            const usersData = Array.isArray(res.data)
                ? res.data
                : res.data.users || res.data.data || [];

            setUsers(usersData);
        } catch (err) {
            console.log(err.response?.data);
        }
    };

    // ✅ FETCH TEAMS
    const fetchTeams = async () => {
        const res = await API.get("/teams", {
            headers: { Authorization: `Bearer ${token}` },
        });
        setTeams(res.data);
    };

    // ✅ FETCH TASKS
    const fetchTasks = async () => {
        try {
            const res = await API.get("/tasks", {
                headers: { Authorization: `Bearer ${token}` },
            });
            setTasks(res.data);
        } catch (err) {
            console.log(err.response?.data || err.message);
            alert("Invalid Tasks ❌");
        }
    };

    // ✅ HANDLE TEAM CHANGE (PER TASK)
    const handleTeamChange = async (taskId, selectedTeamId) => {
        try {
            const res = await API.get(`/teams/${selectedTeamId}/members`);

            setTaskSelections((prev) => ({
                ...prev,
                [taskId]: {
                    teamId: selectedTeamId,
                    members: res.data,
                    leaderId: "",
                },
            }));
        } catch (err) {
            console.error(err);
        }
    };

    // ✅ HANDLE LEADER CHANGE
    const handleLeaderChange = (taskId, leaderId) => {
        setTaskSelections((prev) => ({
            ...prev,
            [taskId]: {
                ...prev[taskId],
                leaderId,
            },
        }));
    };

    // ✅ ASSIGN TEAM + LEADER
    const handleAssignTeam = async (taskId) => {
        const data = taskSelections[taskId];

        if (!data?.teamId || !data?.leaderId) {
            alert("Select team and leader");
            return;
        }

        try {
            await API.put(
                `/tasks/${taskId}/assign`,
                {
                    team_id: Number(data.teamId),
                    leader_id: Number(data.leaderId),
                },
                {
                    headers: {
                        Authorization: `Bearer ${token}`,
                    },
                }
            );

            alert("Task assigned successfully ✅");
            fetchTasks();
        } catch (err) {
            console.error(err.response?.data || err);
        }
    };

    // ✅ UPDATE STATE
    const updateState = async (taskId, newState) => {
        try {
            await API.put(
                `/tasks/${taskId}/state?new_state=${newState}`,
                {},
                {
                    headers: {
                        Authorization: `Bearer ${token}`,
                    },
                }
            );

            fetchTasks();
        } catch (err) {
            console.log(err.response?.data || err.message);
            alert("Invalid transition ❌");
        }
    };

    // ✅ CREATE TASK
    const createTask = async () => {
        if (!title || !description || !managerId || !deadline) {
            alert("Please fill all fields ❌");
            return;
        }

        try {
            await API.post(
                "/tasks",
                {
                    title,
                    description,
                    manager_id: parseInt(managerId),
                    deadline,
                },
                {
                    headers: {
                        Authorization: `Bearer ${token}`,
                    },
                }
            );

            setTitle("");
            setDescription("");
            setManagerId("");
            setDeadline("");

            fetchTasks();
        } catch (err) {
            console.log(err.response?.data || err.message);
            alert("Task creation failed ❌");
        }
    };

    useEffect(() => {
        if (token) {
            fetchTasks();
            fetchUsers();
            fetchTeams();
        }
    }, [token]);

    return (
        <div className="container">
            <h2 style={{ marginBottom: "20px" }}>📋 Tasks Dashboard</h2>

            {tasks.length === 0 && <p>No tasks available</p>}

            {/* CREATE TASK */}
            <div style={{ marginBottom: "20px" }}>
                <h3>Create Task</h3>

                <input
                    placeholder="Title"
                    value={title}
                    onChange={(e) => setTitle(e.target.value)}
                />
                <br /><br />

                <input
                    placeholder="Description"
                    value={description}
                    onChange={(e) => setDescription(e.target.value)}
                />
                <br /><br />

                <select
                    value={managerId}
                    onChange={(e) => setManagerId(e.target.value)}
                >
                    <option value="">Select Manager</option>
                    {users
                        .filter(
                            (user) => user.role === "Admin" || user.role === "Manager"
                        )
                        .map((user) => (
                            <option key={user.id} value={user.id}>
                                {user.email} ({user.role})
                            </option>
                        ))}
                </select>

                <br /><br />

                <input
                    type="date"
                    value={deadline}
                    onChange={(e) => setDeadline(e.target.value)}
                />

                <br /><br />

                <button onClick={createTask}>Create Task</button>
            </div>

            {/* TASK LIST */}
            {tasks.map((task) => (
                <div
                    key={task.id}
                    className="card"
                    
                >
                    <h3>{task.title}</h3>
                    <p>{task.description}</p>
                    <p>Status: <strong>{task.state}</strong></p>
                    <p>
                        Deadline:{" "}
                        <strong>
                            {new Date(task.deadline).toLocaleDateString()}
                        </strong>
                    </p>

                    <p>
                        Team: {getTeamById(task.team_id)?.name || "Not Assigned"}
                    </p>

                    <p>
                        Leader: {getUserById(task.leader_id)?.name || "Not Assigned"}
                    </p>

                    {/* ASSIGN TEAM */}
                    <div className="container">
                        <h4>Assign Team</h4>

                        <select
                            onChange={(e) =>
                                handleTeamChange(task.id, e.target.value)
                            }
                        >
                            <option value="">Select Team</option>
                            {teams.map((team) => (
                                <option key={team.id} value={team.id}>
                                    {team.name}
                                </option>
                            ))}
                        </select>

                        <select
                            onChange={(e) =>
                                handleLeaderChange(task.id, e.target.value)
                            }
                        >
                            <option value="">Select Leader</option>
                            {(taskSelections[task.id]?.members || []).map(
                                (member) => (
                                    <option key={member.id} value={member.id}>
                                        {member.name || member.email}
                                    </option>
                                )
                            )}
                        </select>

                        <button onClick={() => handleAssignTeam(task.id)}>
                            Assign Team
                        </button>
                    </div>

                    {/* STATE TRANSITIONS */}
                    <div style={{ marginTop: "10px" }}>
                        {transitions[task.state]?.map((nextState) => (
                            <button
                                key={nextState}
                                onClick={() => updateState(task.id, nextState)}
                                style={{
                                    marginRight: "10px",
                                    marginTop: "5px",
                                    padding: "5px 10px",
                                    cursor: "pointer",
                                }}
                            >
                                Move to {nextState}
                            </button>
                        ))}
                    </div>
                </div>
            ))}
        </div>
    );
};

export default Tasks;