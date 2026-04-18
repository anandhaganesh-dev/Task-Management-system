import { BrowserRouter, Routes, Route, Navigate } from "react-router-dom";
import Login from "../pages/Login";
import Register from "../pages/Register";
import Dashboard from "../pages/Dashboard";
import Tasks from "../pages/Tasks";
import Teams from "../pages/Teams";
import { useContext } from "react";
import { AuthContext } from "../context/AuthContext";
import Navbar from "../components/Navbar";

const AppRoutes = () => {
    const { token } = useContext(AuthContext);

    return (
        <BrowserRouter>
            <Navbar />
            <Routes>
                <Route path="/" element={<Login />} />
                <Route path="register" element={<Register />} />
                <Route
                    path="/dashboard"
                    element={token ? <Dashboard /> : <Navigate to="/" />}
                />
                <Route path="/tasks"
                    element={token ? <Tasks /> : <Navigate to="/" />}
                />
                <Route
                    path="/teams"
                    element={token ? <Teams /> : <Navigate to="/" />}
                />
            </Routes>
        </BrowserRouter>
    );
};

export default AppRoutes;