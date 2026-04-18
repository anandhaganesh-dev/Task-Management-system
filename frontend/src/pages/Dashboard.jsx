import { useContext } from "react";
import { AuthContext } from "../context/AuthContext";
import { useNavigate, Link } from "react-router-dom";


const Dashboard = () => {
    const { setToken } = useContext(AuthContext);
    const navigate = useNavigate();

    const handleLogout = () => {
        setToken(null);
        navigate("/");
    };

    return (
        <div>
            <h1>Dashboard 🚀</h1>
            <Link to="/tasks">Go to Tasks</Link>
            <Link to="/teams">Go to Teams</Link>
            <button onClick={handleLogout}>Logout</button>

            <h2>Welcome User 🎉</h2>
        </div>
    );
};

export default Dashboard;