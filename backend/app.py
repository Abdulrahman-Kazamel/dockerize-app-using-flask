from flask import Flask, jsonify, redirect, request ,render_template , url_for
from flask_cors import CORS
import psycopg2
from psycopg2.extras import RealDictCursor
from connection import get_database_connection

from prometheus_client import Counter, generate_latest, CONTENT_TYPE_LATEST

from dotenv import load_dotenv
load_dotenv()



api = Flask(__name__)
CORS(api)


###############------------------------------############
#  get all todos
###############------------------------------############
@api.route('/api/v1/todos', methods=['GET'])
def get_todos():
    try:
        postgres_conn = get_database_connection()
        cursor = postgres_conn.cursor(cursor_factory=RealDictCursor)

        cursor.execute("SELECT * FROM todos")
        response = cursor.fetchall()
  
        return jsonify(response), 200
    
    except Exception as e:
        print (e)
        return jsonify({"error": str(e)}), 500
    finally:
        if cursor:
            cursor.close()

        if postgres_conn:
            postgres_conn.close()

###############------------------------------############
#  get specfic todo
###############------------------------------############

@api.route('/api/v1/todos/<int:id>', methods=['GET'])
def get_todo(id):
    try:
        postgres_conn = get_database_connection()
        cursor = postgres_conn.cursor(cursor_factory=RealDictCursor)

        cursor.execute("SELECT * FROM todos Where id = %s", (id,))
        todo = cursor.fetchone()
        if not todo:
            return jsonify({"error": "Todo not found"}), 404
        
        return jsonify(todo), 200
    
    except Exception as e:
        print (e)
        return jsonify({"error": str(e)}), 500
    finally:
        if cursor:
            cursor.close()

        if postgres_conn:
            postgres_conn.close()


###############------------------------------############
#  Create/Post todo
###############------------------------------############


@api.route('/api/v1/todos', methods=['POST'])
def create_todo():
    try:
        postgres_conn = get_database_connection()
        cursor = postgres_conn.cursor(cursor_factory=RealDictCursor)
    
        title = request.get_json().get('title')
        description = request.get_json().get('description')

        if not title:
            return jsonify({"error": "Title is required"}), 400

        cursor.execute(
            """
            INSERT INTO todos (title, description)
            VALUES (%s, %s)
            RETURNING *
            """,
            (title, description)
        )

        new_todo = cursor.fetchone()
        postgres_conn.commit()

        return jsonify(new_todo), 201  

    except Exception as e:
        print(e)
        return jsonify({"error": str(e)}), 500

    finally:
        if cursor:
            cursor.close()

        if postgres_conn:
            postgres_conn.close()

###############------------------------------############
#  update todo
###############------------------------------############


@api.route('/api/v1/todos/<int:id>', methods=['PUT'])
def update_todo(id):

    try:
        postgres_conn = get_database_connection()
        cursor = postgres_conn.cursor(cursor_factory=RealDictCursor)

        cursor.execute("UPDATE todos SET title = %s, description = %s WHERE id = %s", (request.get_json().get('title'), request.get_json().get('description'), id))
       
        if cursor.rowcount == 0:
            return jsonify({"error":"Todo not found"}), 404
        
        postgres_conn.commit()

        return jsonify({"message": f"Todo {id} has been updated"}), 200

    except Exception as e:
        print(e)
        return jsonify({"error": str(e)}), 500
    finally:
        if cursor:
            cursor.close()

        if postgres_conn:
            postgres_conn.close()




###############------------------------------############
#  delete  todo
###############------------------------------############


@api.route('/api/v1/todos/<int:id>', methods=['DELETE'])
def delete_todo(id):
    try:
        postgres_conn = get_database_connection()
        cursor = postgres_conn.cursor(cursor_factory=RealDictCursor)

        cursor.execute("Delete FROM todos Where id = %s", (id,))

        if cursor.rowcount == 0:
            return jsonify({"error":"Todo not found"}), 404

        postgres_conn.commit()

        return jsonify({"message": f"Todo {id} has been deleted"}), 200

    except Exception as e:
        print (e)
        return jsonify({"error": str(e)}), 500
    finally:
        if cursor:
            cursor.close()

        if postgres_conn:
            postgres_conn.close()


###############------------------------------############
#  Health Check
###############------------------------------############

@api.route('/health', methods=['GET'])
def health():
# This endpoint is used to check whether the API is running.

    return jsonify({"status": "healthy"}), 200


###############------------------------------############
#  REQUEST count for prometheus
###############------------------------------############

REQUEST_COUNT = Counter(
    "http_requests_total",
    "Total HTTP Requests"
)

###############------------------------------############
#  prometheus metrics endpoint
###############------------------------------############

@api.route("/api/metrics")
def metrics():
    return generate_latest(), 200, {
        "Content-Type": CONTENT_TYPE_LATEST
    }

@api.before_request
def before_request():
    REQUEST_COUNT.inc()


###############------------------------------############
#  start the program with specfic parameters
###############------------------------------############

if __name__ == '__main__':
    api.run(debug=True,host='0.0.0.0', port=8000)

