# Google Sheets API


# Setup
Clone the repository:

    git clone git@github.com:member10-ireg/Sheety.co-Backend-by-Kalkidan.git

Install the dependencies:

    pip install -r requirements.txt

Set up Google OAuth credentials:

    Add your OAuth credentials in the .env

Run the Django server:

    python manage.py runserver


## Endpoints

### 1. Get Sheet Titles
Retrieve all sheet titles from a Google Sheet.

- **URL**: `/api/sheet/`
- **Method**: `GET`
- **Query Params**: 
  - `sheet_url`: (required) The URL of the Google Sheet.


## 2. Get Sheet Data
Fetch data from a specific sheet.

- **URL**: `/api/sheet/<sheet_title>/`
- **Method**: `GET`
- **Query Params**: 
  - `sheet_url`: (required) The URL of the Google Sheet.


3. Add Data to Sheet
Add data rows to a specific sheet.


- **URL**: `/api/sheet/<sheet_title>`
- **Method**: `POST`
- **Query Params**: 
  - `sheet_url`: (required) The URL of the Google Sheet.


4. Get Row Data
Retrieve data for a specific row in the sheet.

- **URL**: `/api/sheet/<sheet_title>/<row_id>/`
- **Method**: `GET`
- **Query Params**: 
  - `sheet_url`: (required) The URL of the Google Sheet.


5. Update Row Data
Update data for a specific row in the sheet.

- **URL**: `/api/sheet/<sheet_title>/<row_id>/`
- **Method**: `PUT`
- **Query Params**: 
  - `sheet_url`: (required) The URL of the Google Sheet.
  - `Body`: JSON object containing updated row data.



6. Delete Row Data
Delete a specific row from the sheet.

- **URL**: `/api/sheet/<sheet_title>/<row_id>/`
- **Method**: `DELETE`
- **Query Params**: 
  - `sheet_url`: (required) The URL of the Google Sheet.



