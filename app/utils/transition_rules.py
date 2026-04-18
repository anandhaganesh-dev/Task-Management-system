TRANSITION_MATRIX = {
    ("Created", "Assigned"): ["Admin", "Manager"],
    ("Assigned", "InProgress"): ["Manager", "Leader"],
    ("InProgress", "Completed"): ["Leader"],
    ("Completed", "Approved"): ["Admin", "Manager"],
    # backward transitions (optional)
    ("Completed", "Assigned"): ["Admin", "Manager"],
    ("InProgress", "Assigned"): ["Manager", "Admin"],
    ("Completed", "InProgress"): ["Manager", "Admin"],
}


def can_transition(user, task, new_state: str) -> bool:

    current_state = task.state

    # 🔹 Step 1: Check if transition exists
    key = (current_state, new_state)
    allowed_roles = TRANSITION_MATRIX.get(key)

    if not allowed_roles:
        return False  # invalid transition

    role = user.role.value

    # 🔹 Step 2: Admin override
    if role == "Admin":
        return True

    # 🔹 Step 3: Manager check
    if role == "Manager":
        return "Manager" in allowed_roles and task.manager_id == user.id

    # 🔹 Step 4: Leader check (member acting as leader)
    if role == "Member":
        if task.leader_id == user.id:
            return "Leader" in allowed_roles

    return False
