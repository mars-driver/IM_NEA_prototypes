if __name__ == "__main__":
    import sqlite3

    # define connection and cursor
    connection = sqlite3.connect("database.db")
    cursor = connection.cursor()

    # create tables

    # ACCOUNT TABLE
    create_account = """
    CREATE TABLE IF NOT EXISTS account(
    account_id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT,
    email TEXT,
    double_hashed_password TEXT,
    salt TEXT,
    locked INTEGER
    )"""
    cursor.execute(create_account)

    # FRIENDS TABLE
    create_friends = """
    CREATE TABLE IF NOT EXISTS friends(
    username_1 TEXT,
    username_2 TEXT,
    messages BLOB,
    PRIMARY KEY (username_1, username_2),
    FOREIGN KEY (username_1) REFERENCES account (username),
    FOREIGN KEY (username_2) REFERENCES account (username)
    )"""
    cursor.execute(create_friends)

    # MESSAGE TABLE
    create_message = """
    CREATE TABLE IF NOT EXISTS message(
    message_id INTEGER PRIMARY KEY AUTOINCREMENT,
    sender TEXT,
    recipient TEXT,
    message TEXT,
    time_sent TEXT,
    FOREIGN KEY (sender) REFERENCES account (username),
    FOREIGN KEY (recipient) REFERENCES account (username)
    )"""
    cursor.execute(create_message)

    # close connection
    connection.commit()
    connection.close()

    # fill database (test data)

    con = sqlite3.connect("database.db")
    c = con.cursor()

    add_accounts = [
        ("existinguser1", "None", "460623bf715bfc5ca871e91bdfbfe90bdf745dd4f4eb10cd02418e237a143efe",
                                 "31975e6429893d51f4eeecd793dc4235", False),
        ("janeSmith123", "None", "3212bd7ab91e82ec1f7bd84036e7b70fc8de30893bf6e33b9a6fcc05b8afc7e7",
                                "a2597646e630b7905301ed9495f55796", True),
        ("marsjdriver", "marsjdriver+im_nea@gmail.com", "f2d610bb7d523a2b0c75d099c616b23f9d7e1699dbe76d921fb6787cf806fbe4",
                               "eff83ac16979a3737bc1d0501a9b6a73", False),
        ("admin", "", "", "", False) # added for testing
    ]

    add_friends = [
        ("marsjdriver", "existinguser1"),
        ("existinguser1", "janeSmith123")
    ]

    c.executemany("INSERT INTO account (username, email, double_hashed_password, salt, locked) VALUES(?, ?, ?, ?, ?)", add_accounts)
    c.executemany("INSERT INTO friends (username_1, username_2) VALUES(?, ?)", add_friends)

    con.commit()
    con.close()