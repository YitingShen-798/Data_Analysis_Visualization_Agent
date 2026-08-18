from database_registry import (
    list_registered_databases, 
    register_database,)

# Define user roles and their database access
USERS = {
    "alice": {
        "role": "user",
        "databases": ["chinook"],
    },
    "bob": {
        "role": "user",
        "databases": [],
    },
    "zoe": {
        "role": "admin",
        "databases": [],
    },
}

# Get a user by their username
def get_user(user_name: str) -> dict:
    user = USERS.get(user_name)

    if user is None:
        raise ValueError(
            f"Unknown user: {user_name}"
        )

    return user

# Get the list of databases a user has access to (admin users have access to all databases)
def get_allowed_databases(user_name: str) -> list[str]:
    user = get_user(user_name)

    if user["role"] == "admin":
        return list_registered_databases()

    return user["databases"]

# Admin users have access to all databases, while regular users have access only to specific databases. This function checks if a user has access to a specific database.
def has_database_access(
    user_name: str,
    database_name: str,
) -> bool:
    return database_name in get_allowed_databases(user_name)

# Check if a user has access to a specific database
def check_database_access(
    user_name: str,
    database_name: str,
) -> None:

    if not has_database_access(
        user_name,
        database_name,
    ):
        raise PermissionError(
            f"User '{user_name}' does not have access "
            f"to database '{database_name}'."
        )
        
# Grant a user access to a specific database (only admin users can grant access)     
def grant_database_access(
    admin_name: str,
    user_name: str,
    database_name: str,
) -> None:

    admin = get_user(admin_name)

    if admin["role"] != "admin":
        raise PermissionError(
            f"User '{admin_name}' is not an admin."
        )

    user = get_user(user_name)

    if database_name not in list_registered_databases():
        raise ValueError(
            f"Unknown database: {database_name}"
        )

    if database_name not in user["databases"]:
        user["databases"].append(database_name)

# Revoke a user's access to a specific database (only admin users can revoke access)       
def revoke_database_access(
    admin_name: str,
    user_name: str,
    database_name: str,
) -> None:

    admin = get_user(admin_name)

    if admin["role"] != "admin":
        raise PermissionError(
            f"User '{admin_name}' is not an admin."
        )

    user = get_user(user_name)

    if database_name in user["databases"]:
        user["databases"].remove(database_name)

# Add a new database to the registry and grant access to the owner (if not admin)
def add_database_for_user(
    user_name: str,
    database_name: str,
    path: str,
) -> None:

    user = get_user(user_name)

    register_database(
        database_name=database_name,
        path=path,
        owner=user_name,
    )

    if user["role"] != "admin":
        user["databases"].append(database_name)