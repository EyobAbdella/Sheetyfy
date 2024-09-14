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

## 1. Get Sheet ProjectName, SheetId, Titles
Retrieve all sheet titles from a Google Sheet.

- **URL**: `/api/sheet/`
- **Method**: `GET`
- **Query Params**: 
  - `sheet_url`: (required) The URL of the Google Sheet.
- **Example**: 
  GET http://127.0.0.1:8000/api/sheet/?sheet_url={your_sheet_url}


## 2. Create Project
Fetch data from a specific sheet.

- **URL**: `/api/sheet/`
- **Method**: `GET`
- **Query Params**: 
  - `sheet_url`: (required) The URL of the Google Sheet.
- **Example**: 
  POST http://127.0.0.1:8000/api/sheet/{your_sheet_title}/?sheet_url={your_sheet_url}

## 3. Get Sheet Projects
Retrieve all sheet titles from a Google Sheet.

- **URL**: `/api/sheet/`
- **Method**: `GET`
- **Example**: 
  GET http://127.0.0.1:8000/api/sheet/projects

## 4. Get Sheet Data
Retrieve all sheet titles from a Google Sheet.

- **URL**: `/api/sheet/<uuid>/<project_name>/<sheet_title>`
- **Method**: `GET`
- **Example**: 
  GET http://127.0.0.1:8000/api/sheet/5efd76db-d9ea-4781-9567-542de4efb7e1/Year/StudentList


## 5. Add Data to Sheet
Add data rows to a specific sheet.


- **URL**: `/api/sheet/<uuid>/<project_name>/<sheet_title>`
- **Method**: `POST`
- **Example**: 
  POST http://127.0.0.1:8000/api/sheet/5efd76db-d9ea-4781-9567-542de4efb7e1/Year/StudentList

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



## 6. Get Row Data
Retrieve data for a specific row in the sheet.

- **URL**: `/api/sheet/<uuid>/<project_name>/<sheet_title>/<row_id>`
- **Method**: `GET`
- **Example**: 
    GET http://127.0.0.1:8000/api/sheet/5efd76db-d9ea-4781-9567-542de4efb7e1/Year/StudentList/2



## 7. Update Row Data
Update data for a specific row in the sheet.

- **URL**: `/api/sheet/<uuid>/<project_name>/<sheet_title>/<row_id>`
- **Method**: `PUT`
- **Example**: 
    PUT http://127.0.0.1:8000/api/sheet/5efd76db-d9ea-4781-9567-542de4efb7e1/Year/StudentList/2
    

    Body:
    {
      "row_id": {row_id},
      "Profession": "Engineer"
    }



## 8. Delete Row Data
Delete a specific row from the sheet.

- **URL**: `/api/sheet/<uuid>/<project_name>/<sheet_title>/<row_id>`
- **Method**: `DELETE`
- **Example**: 
    DELETE http://127.0.0.1:8000/api/sheet/5efd76db-d9ea-4781-9567-542de4efb7e1/Year/StudentList/2



### 9. Sheet Project Auth

# 1.None
      POST http://127.0.0.1:8000/api/sheet/<UUID>/<project_name>/auth/none

# 2. Basic 
    POST http://127.0.0.1:8000/api/sheet/<UUID>/<project_name>/auth/basic/
     {
      "username": "Hello",
      "password": "Hello"

     }

# 2. Basic 
    POST http://127.0.0.1:8000/api/sheet/<UUID>/<project_name>/auth/bearer-token/
     {
      "token": "",

    }


### 10. Sheet Templates
  # 1.Get Sheet Templates

    GET http://127.0.0.1:8000/api/sheet/templates

  # 2. Create Sheet Template
    POST http://127.0.0.1:8000/api/sheet/templates

    {
      "template_name": "restaurant_menu"
    }

