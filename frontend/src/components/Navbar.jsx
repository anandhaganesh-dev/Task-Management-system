import { Link } from "react-router-dom";

function Navbar() {
    return (
        <nav style={{
            display: "flex",
            justifyContent: "space-between",
            padding: "15px",
            background: "#1e293b",
            color: "white"
        }}>
            <h2>Task Manager</h2>

            <div>
                <Link to="/" style={{ marginRight: "15px", color: "white" }}>
                    Tasks
                </Link>

                <Link to="/teams" style={{ color: "white" }}>
                    Teams
                </Link>
            </div>
        </nav>
    );
}

export default Navbar;