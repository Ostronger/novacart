from flask import Flask, jsonify, request
from decimal import Decimal, InvalidOperation

import logging
import psycopg2
import redis

from config import Config

from database import (
    init_db,
    check_db,
    get_products,
    create_product
)

from cache import (
    check_cache,
    get_cached_products,
    set_cached_products,
    invalidate_cache
)


app = Flask(__name__)

logging.basicConfig(level=logging.INFO)

# Initialisation de la base de données
init_db()


@app.get("/")
def home():
    return jsonify({
        "application": "NovaCart",
        "message": "Welcome to NovaCart API",
        "status": "running"
    }), 200


@app.get("/health")
def health():
    db_status = check_db()
    cache_status = check_cache()

    healthy = db_status and cache_status

    return jsonify({
        "status": "healthy" if healthy else "unhealthy",
        "services": {
            "app": "up",
            "database": "up" if db_status else "down",
            "cache": "up" if cache_status else "down"
        }
    }), 200 if healthy else 503


@app.get("/products")
def list_products():
    try:
        products = get_cached_products()

        if products is not None:
            app.logger.info("Products cache HIT")

            return jsonify({
                "source": "cache",
                "products": products
            }), 200

        app.logger.info("Products cache MISS")

        products = get_products()
        set_cached_products(products)

        return jsonify({
            "source": "database",
            "products": products
        }), 200

    except (psycopg2.Error, redis.RedisError):
        app.logger.exception("Unable to retrieve products")

        return jsonify({
            "error": "Service unavailable"
        }), 503


@app.post("/products")
def add_product():
    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({
            "error": "Invalid JSON body"
        }), 400

    name = data.get("name")
    price = data.get("price")

    if not isinstance(name, str) or not name.strip():
        return jsonify({
            "error": "Product name is required"
        }), 400

    name = name.strip()

    if len(name) > 255:
        return jsonify({
            "error": "Product name is too long"
        }), 400

    try:
        price = Decimal(str(price))

        if (
            not price.is_finite()
            or price < 0
            or price > Decimal("99999999.99")
            or price != price.quantize(Decimal("0.01"))
        ):
            raise ValueError

    except (InvalidOperation, ValueError):
        return jsonify({
            "error": "Invalid product price"
        }), 400

    try:
        product = create_product(name, price)

    except psycopg2.Error:
        app.logger.exception("Unable to create product")

        return jsonify({
            "error": "Database unavailable"
        }), 503

    try:
        invalidate_cache()

    except redis.RedisError:
        app.logger.exception("Cache invalidation failed")

    app.logger.info("Product created: %s", product["id"])

    return jsonify(product), 201


if __name__ == "__main__":
    app.run(
        host=Config.APP_HOST,
        port=Config.APP_PORT
    )