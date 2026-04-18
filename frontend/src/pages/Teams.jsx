import { useState, useEffect, useContext } from "react";
import API from "../api/axios";
import { AuthContext } from "../context/AuthContext";

const Teams = () => {
    const { token } = useContext(AuthContext);

    const [name, setName] = useState("");
    const [description, setDescription] = useState("");
    const [managerId, setManagerId] = useState("");
    const [users, setUsers] = useState([]); // ✅ FIXED
    const [teams, setTeams] = useState([]);

    const [selectedMembers, setSelectedMembers] = useState({});
    const [teamSelections, setTeamSelections] = useState({}); // ✅ per-team state

    // ✅ Fetch users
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

    // ✅ Fetch teams
    const fetchTeams = async () => {
        try {
            const res = await API.get("/teams", {
                headers: { Authorization: `Bearer ${token}` },
            });
            setTeams(res.data);
        } catch (err) {
            console.log(err.response?.data);
        }
    };

    // ✅ Create team
    const createTeam = async () => {
        if (!name || !managerId || !description) {
            alert("Fill all fields ❌");
            return;
        }

        try {
            await API.post(
                "/teams",
                {
                    name,
                    description,
                    manager_id: parseInt(managerId),
                },
                {
                    headers: { Authorization: `Bearer ${token}` },
                }
            );

            setName("");
            setDescription("");
            setManagerId("");

            fetchTeams();
        } catch (err) {
            console.log(err.response?.data);
        }
    };

    // ✅ Fetch members per team
    const handleFetchMembers = async (teamId) => {
        try {
            const res = await API.get(`/teams/${teamId}/members`);

            setTeamSelections((prev) => ({
                ...prev,
                [teamId]: {
                    ...prev[teamId],
                    members: res.data,
                },
            }));
        } catch (err) {
            console.error(err);
        }
    };

    // ✅ Select leader
    const handleLeaderChange = (teamId, leaderId) => {
        setTeamSelections((prev) => ({
            ...prev,
            [teamId]: {
                ...prev[teamId],
                leaderId,
            },
        }));
    };

    // ✅ Assign leader
    const handleAssignLeader = async (teamId) => {
        const data = teamSelections[teamId];

        if (!data?.leaderId) {
            alert("Select leader ❌");
            return;
        }

        try {
            await API.put(
                `/teams/${teamId}/leader?leader_id=${data.leaderId}`,
                {},
                {
                    headers: { Authorization: `Bearer ${token}` },
                }
            );

            alert("Leader assigned ✅");
            fetchTeams();
        } catch (err) {
            console.error(err.response?.data || err);
        }
    };

    // ✅ Assign members
    const handleAssignMembers = async (teamId) => {
        const members = selectedMembers[teamId] || [];

        try {
            for (let userId of members) {
                await API.post(
                    `/teams/${teamId}/members`,
                    { user_id: userId },
                    {
                        headers: { Authorization: `Bearer ${token}` },
                    }
                );
            }

            alert("Members assigned ✅");
            fetchTeams();
        } catch (err) {
            console.error(err.response?.data || err);
        }
    };

    useEffect(() => {
        if (token) {
            fetchUsers();
            fetchTeams();
        }
    }, [token]);

    return (
        <div className="container">
            <h2>Teams 👥</h2>

            {/* CREATE TEAM */}
            <div style={{ marginBottom: "20px" }}>
                <h3>Create Team</h3>

                <input
                    placeholder="Team Name"
                    value={name}
                    onChange={(e) => setName(e.target.value)}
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
                            (u) => u.role === "Admin" || u.role === "Manager"
                        )
                        .map((u) => (
                            <option key={u.id} value={u.id}>
                                {u.email} ({u.role})
                            </option>
                        ))}
                </select>

                <br /><br />

                <button onClick={createTeam}>Create Team</button>
            </div>

            {/* TEAM LIST */}
            <h3>All Teams</h3>

            {teams.map((team) => (
                <div
                    key={team.id}
                    className="card"
                >
                    <h4>{team.name}</h4>
                    <p>{team.description}</p>

                    <p>
                        Manager:{" "}
                        {users.find((u) => u.id === team.manager_id)?.email ||
                            "Unknown"}
                    </p>

                    <p>
                        Leader: {team.leader?.email || "Not Assigned"}
                    </p>

                    {/* MEMBERS */}
                    <h4>Members</h4>
                    <ul>
                        {team.members?.map((id) => {
                            const user = users.find((u) => u.id === id);
                            return <li key={id}>{user?.email}</li>;
                        })}
                    </ul>

                    {/* ADD MEMBERS */}
                    <h4>Add Members</h4>
                    <select
                        multiple
                        onChange={(e) => {
                            const values = Array.from(
                                e.target.selectedOptions,
                                (opt) => opt.value
                            );
                            setSelectedMembers((prev) => ({
                                ...prev,
                                [team.id]: values,
                            }));
                        }}
                    >
                        {users.map((u) => (
                            <option key={u.id} value={u.id}>
                                {u.email}
                            </option>
                        ))}
                    </select>

                    <br /><br />

                    <button onClick={() => handleAssignMembers(team.id)}>
                        Assign Members
                    </button>

                    {/* ASSIGN LEADER */}
                    <h4 style={{ marginTop: "15px" }}>Assign Leader</h4>

                    <button onClick={() => handleFetchMembers(team.id)}>
                        Load Members
                    </button>

                    <br /><br />

                    <select
                        onChange={(e) =>
                            handleLeaderChange(team.id, e.target.value)
                        }
                    >
                        <option value="">Select Leader</option>
                        {(teamSelections[team.id]?.members || []).map(
                            (member) => (
                                <option key={member.id} value={member.id}>
                                    {member.email}
                                </option>
                            )
                        )}
                    </select>

                    <button onClick={() => handleAssignLeader(team.id)}>
                        Assign Leader
                    </button>
                </div>
            ))}
        </div>
    );
};

export default Teams;