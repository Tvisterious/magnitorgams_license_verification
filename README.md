# magnitorgams_license_verification

![Figure 1](pics/figure1.png)

## 1. General Description

This project was created as a prototype demonstrating the capabilities of simple online license verification for client software through server requests within a local environment.

The project provides basic protection for client software based on several requirements:
- The client application must be running the latest version
- The user must be authorized and verified by an administrator
- The user's devices (identified by MAC address) must be approved

When all requirements are satisfied, the user receives a license that allows the application to operate locally for a specified period. After the license expires, a new server connection and license request are required.

![Figure 2](pics/figure2.png)

The project consists of three components:

- **Client Mini-Application** — Enables user authentication, registration, access requests, and device registration by MAC address. After successful authorization, the application remains in an authorized state for 5 seconds (usage simulation). A connection to the license verification server is required to access the application's functionality.
![Figure 1](pics/figure3.png)

- **License Verification Server** — Includes a web UI designed for application administrators. Features include:
  - Monitoring active users of the client software
  - Viewing analysts (users)
  - Granting, blocking, or unblocking access
  - Monitoring devices per analyst
  - Approving or blocking analyst devices
  - Validating licenses upon client software requests
  - Setting the minimum required client software version
  - Logging server interactions
![Figure 1](pics/figure5.png)

- **Database** — Stores all information about users, devices, and logs.
![Figure 1](pics/figure4.png)

## 2. Repository Contents

- **FastAPI server** — located in `server/backend`
- **Web UI** (JavaScript + HTML + CSS) — located in `server/admin-panel`
- **Client software source code** — located in `client/`
- **Client software executable** — `MagnetogramClient.exe`
- **PostgreSQL database restore file** — located in `database/`

## 3. How to Run

**Step 1**
Clone or download the repository to a convenient location on your machine.

**Step 2 (Docker — Recommended)**
If you have Docker installed, simply open the `/server` directory in a terminal and run:

```bash
docker-compose up
```

Then skip to **Step 6**.

**Step 2 (Alternative):** Open the `/server/backend` folder in a terminal and install the dependencies:

```bash
pip install -r requirements.txt
```

Then create an empty PostgreSQL database named `licensedb`.

**Step 3:** In the `server/backend/` folder, create a configuration file named `.env` with the following fields. Fill in the values according to your database settings:

```env
# PostgreSQL
POSTGRES_USER=*Fill in*
POSTGRES_PASSWORD=*Fill in*
POSTGRES_DB=licensedb

# JWT Settings
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_DAYS=30

# CORS
ALLOWED_ORIGINS=http://localhost,http://localhost:80,http://frontend
```

**Step 4:** Apply the database migration to populate the newly created database:

```bash
alembic upgrade head
```

**Step 5:** Launch the backend server from the `server/backend/app` folder:

```bash
uvicorn main:app --reload
```

And start the admin panel from the `server/admin-panel` folder:

```bash
npm run dev
```

**Step 6:** Everything is ready. Open your browser and navigate to the Web UI at `http://localhost:80`.

## 4. How to Use

Access the Web UI using the following default credentials:

Login: ```admin```

Password: ```admin123```

Once logged in, you will have access to manage users, software versions, and user devices.

To explore the full workflow:

* Download and launch MagnetogramClient.exe
* Register a new user account
* Approve the user in the admin panel
* Log in through the client application
* Add your device's MAC address
* Approve the device for this user in the admin panel
* Finally, gain access to the application functionality