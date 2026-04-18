import { useState } from "react";
import API from "../api/axios";
import { useNavigate } from "react-router-dom";

const Register = () => {
    const [email, setEmail] = useState("");
    const [password, setPassword] = useState("");
    const navigate = useNavigate();

    const handleRegister = async () => {
        try {
            await API.post("/register", {
                email,
                password,
            });

            alert("Registered Successfully ✅");
            navigate("/");
        } catch (err) {
            console.log(err.response?.data || err.message);
            alert("Registration Failed ❌");
        }
    };
    return (
        <div>
            <h2>Register</h2>

            <input
                type="email"
                placeholder="Email"
                onChange={(e) => setEmail(e.target.value)}
            />

            <button onClick={handleRegister}>Register</button>
        </div>
    );

};

export default Register;