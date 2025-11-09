#!/usr/bin/env python3
"""Simple CLI to perform CRUD operations against the cars table."""
import argparse
import os
from typing import Any, Dict

import psycopg
from psycopg.rows import dict_row

DEFAULT_DSN = "postgresql://postgres:postgres@localhost:5432/local_car_inventory"

def get_connection() -> psycopg.Connection:
    dsn = os.getenv("DATABASE_URL", DEFAULT_DSN)
    return psycopg.connect(dsn)


def list_cars(conn: psycopg.Connection) -> None:
    with conn.cursor(row_factory=dict_row) as cur:
        cur.execute("SELECT * FROM cars ORDER BY car_id;")
        rows = cur.fetchall()
        if not rows:
            print("No cars found.")
            return
        for row in rows:
            print(
                f"#{row['car_id']:>3} | {row['vin']} | {row['model_year']} {row['make']} {row['model']} | "
                f"{row['color']} | ${row['market_value']:.2f}"
            )

def create_car(conn: psycopg.Connection, data: Dict[str, Any]) -> None:
    with conn.cursor(row_factory=dict_row) as cur:
        cur.execute(
            """
            INSERT INTO cars (vin, make, model, model_year, color, market_value)
            VALUES (%(vin)s, %(make)s, %(model)s, %(model_year)s, %(color)s, %(market_value)s)
            RETURNING *;
            """,
            data,
        )
        conn.commit()
        car = cur.fetchone()
        print(f"Created car #{car['car_id']} ({car['vin']}).")

def read_car(conn: psycopg.Connection, car_id: int) -> None:
    with conn.cursor(row_factory=dict_row) as cur:
        cur.execute("SELECT * FROM cars WHERE car_id = %s;", (car_id,))
        car = cur.fetchone()
        if not car:
            print(f"Car #{car_id} not found.")
            return
        print(car)

def update_car(conn: psycopg.Connection, car_id: int, data: Dict[str, Any]) -> None:
    assignments = ", ".join(f"{col} = %({col})s" for col in data)
    sql = f"UPDATE cars SET {assignments} WHERE car_id = %(car_id)s RETURNING *;"
    data = {**data, "car_id": car_id}
    with conn.cursor(row_factory=dict_row) as cur:
        cur.execute(sql, data)
        car = cur.fetchone()
        if not car:
            print(f"Car #{car_id} not found.")
            return
        conn.commit()
        print(f"Updated car #{car['car_id']}.")

def delete_car(conn: psycopg.Connection, car_id: int) -> None:
    with conn.cursor() as cur:
        cur.execute("DELETE FROM cars WHERE car_id = %s RETURNING car_id;", (car_id,))
        deleted = cur.fetchone()
        if not deleted:
            print(f"Car #{car_id} not found.")
            return
        conn.commit()
        print(f"Deleted car #{car_id}.")

def main() -> None:
    parser = argparse.ArgumentParser(description="Cars CRUD helper")
    sub = parser.add_subparsers(dest="command", required=True)

    sub.add_parser("list", help="List all cars")

    create_parser = sub.add_parser("create", help="Create a car")
    create_parser.add_argument("vin")
    create_parser.add_argument("make")
    create_parser.add_argument("model")
    create_parser.add_argument("model_year", type=int)
    create_parser.add_argument("color")
    create_parser.add_argument("market_value", type=float)

    read_parser = sub.add_parser("read", help="Fetch one car by ID")
    read_parser.add_argument("car_id", type=int)

    update_parser = sub.add_parser("update", help="Update a car by ID")
    update_parser.add_argument("car_id", type=int)
    update_parser.add_argument("vin")
    update_parser.add_argument("make")
    update_parser.add_argument("model")
    update_parser.add_argument("model_year", type=int)
    update_parser.add_argument("color")
    update_parser.add_argument("market_value", type=float)

    delete_parser = sub.add_parser("delete", help="Delete a car by ID")
    delete_parser.add_argument("car_id", type=int)

    args = parser.parse_args()
    with get_connection() as conn:
        if args.command == "list":
            list_cars(conn)
        elif args.command == "create":
            create_car(
                conn,
                {
                    "vin": args.vin,
                    "make": args.make,
                    "model": args.model,
                    "model_year": args.model_year,
                    "color": args.color,
                    "market_value": args.market_value,
                },
            )
        elif args.command == "read":
            read_car(conn, args.car_id)
        elif args.command == "update":
            update_car(
                conn,
                args.car_id,
                {
                    "vin": args.vin,
                    "make": args.make,
                    "model": args.model,
                    "model_year": args.model_year,
                    "color": args.color,
                    "market_value": args.market_value,
                },
            )
        elif args.command == "delete":
            delete_car(conn, args.car_id)

if __name__ == "__main__":
    main()
