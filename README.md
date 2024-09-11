# Google Sheets API


# Setup
Clone the repository:

    git clone git@github.com:member10-ireg/Sheety.co-Backend-by-Kalkidan.git

    cd Sheety.co-Backend-by-Kalkidan

Install the dependencies:

    python3 -m venv venv

    source venv/bin/activate

    pip install -r requirements.txt

Set up Google OAuth credentials:

  Add your OAuth credentials in the .env

Run the Django server:

    python manage.py migrate 

    python manage.py runserver


### Endpoints

## Auth Endpoints
    http://127.0.0.1:8000/oauth/google-oauth2/redirect/


## SheetAPI Endpoints

## 1. Get Sheet Titles
Retrieve all sheet titles from a Google Sheet.

- **URL**: `/api/sheet/`
- **Method**: `GET`
- **Query Params**: 
  - `sheet_url`: (required) The URL of the Google Sheet.
- **Example**: 
  GET http://127.0.0.1:8000/api/sheet/?sheet_url={your_sheet_url}


## 2. Get Sheet Data
Fetch data from a specific sheet.

- **URL**: `/api/sheet/<sheet_title>/`
- **Method**: `GET`
- **Query Params**: 
  - `sheet_url`: (required) The URL of the Google Sheet.
- **Example**: 
  GET http://127.0.0.1:8000/api/sheet/{your_sheet_title}/?sheet_url={your_sheet_url}


## 3. Add Data to Sheet
Add data rows to a specific sheet.


- **URL**: `/api/sheet/<sheet_title>`
- **Method**: `POST`
- **Query Params**: 
  - `sheet_url`: (required) The URL of the Google Sheet.
- **Example**: 
  POST http://127.0.0.1:8000/api/sheet/{your_sheet_title}/?sheet_url={your_sheet_url}

  Body:
    [
      {
        "Name": "Sophia",
        "Age": "27",
        "Country": "USA",
        "Profession": "Doctor"
      },
      {
        "Name": "Mason",
        "Age": "35",
        "Country": "Canada",
        "Profession": "Engineer"
      }
    ]



## 4. Get Row Data
Retrieve data for a specific row in the sheet.

- **URL**: `/api/sheet/<sheet_title>/<row_id>/`
- **Method**: `GET`
- **Query Params**: 
  - `sheet_url`: (required) The URL of the Google Sheet.
- **Example**: 
    GET http://127.0.0.1:8000/api/sheet/{your_sheet_title}/{row_id}/?sheet_url={your_sheet_url}



## 5. Update Row Data
Update data for a specific row in the sheet.

- **URL**: `/api/sheet/<sheet_title>/<row_id>/`
- **Method**: `PUT`
- **Query Params**: 
  - `sheet_url`: (required) The URL of the Google Sheet.
  - `Body`: JSON object containing updated row data.
- **Example**: 
    PUT http://127.0.0.1:8000/api/sheet/{your_sheet_title}/{row_id}/?sheet_url={your_sheet_url}

    Body:
    {
      "row_id": {row_id},
      "Profession": "Engineer"
    }



## 6. Delete Row Data
Delete a specific row from the sheet.

- **URL**: `/api/sheet/<sheet_title>/<row_id>/`
- **Method**: `DELETE`
- **Query Params**: 
  - `sheet_url`: (required) The URL of the Google Sheet.
- **Example**: 
    DELETE http://127.0.0.1:8000/api/sheet/{your_sheet_title}/{row_id}/?sheet_url={your_sheet_url}




