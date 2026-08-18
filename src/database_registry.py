DATABASES = {
    "chinook": {
        "path": "data/chinook.db",
        "type": "sqlite",
        "owner": "alice",
    },
}

# register a new database in the registry
def register_database(
    database_name: str,
    path: str,
    owner: str,
    database_type: str = "sqlite",
) -> None:

    if database_name in DATABASES:
        raise ValueError(
            f"Database '{database_name}' already exists."
        )

    DATABASES[database_name] = {
        "path": path,
        "type": database_type,
        "owner": owner,
    }
    
# list all registered databases in the registry   
def list_registered_databases() -> list[str]:
    return list(DATABASES.keys())

# get the path of a registered database by its name
def get_database_path(database_name: str) -> str:
    database = DATABASES.get(database_name)

    if database is None:
        raise ValueError(
            f"Unknown database: {database_name}"
        )

    return database["path"]