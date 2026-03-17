def user_serialize(user):
    return {
        "fullName": user['full_name'],
        "email": user['email'],
        "is_active": user.get("is_active", False),
        "created_at": user["created_at"],
        "updated_at": user["updated_at"],
    }

def users_serialize(users):
    return [user_serialize(user) for user in users]