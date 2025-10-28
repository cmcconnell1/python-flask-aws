#!/usr/bin/env python
"""
Database seeding script.

Creates sample users and items for development and testing.
"""

import sys
import os

# Add parent directory to path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from app import create_app, db
from app.models import User, Item


def seed_database():
    """Seed the database with sample data."""
    app = create_app('development')

    with app.app_context():
        print("Seeding database with sample data...")

        # Check if data already exists
        if User.query.first():
            print("Database already contains data. Skipping seed.")
            return

        # Create sample users
        users = [
            {
                'email': 'admin@example.com',
                'username': 'admin',
                'password': 'admin123'
            },
            {
                'email': 'john@example.com',
                'username': 'john_doe',
                'password': 'password123'
            },
            {
                'email': 'jane@example.com',
                'username': 'jane_smith',
                'password': 'password123'
            }
        ]

        created_users = []
        for user_data in users:
            user = User(
                email=user_data['email'],
                username=user_data['username']
            )
            user.set_password(user_data['password'])
            db.session.add(user)
            created_users.append(user)
            print(f"  Created user: {user_data['username']} ({user_data['email']})")

        db.session.commit()

        # Create sample items
        items = [
            {
                'name': 'Laptop',
                'description': 'High-performance laptop for development',
                'price': 1299.99,
                'user': created_users[0]
            },
            {
                'name': 'Wireless Mouse',
                'description': 'Ergonomic wireless mouse',
                'price': 49.99,
                'user': created_users[0]
            },
            {
                'name': 'Mechanical Keyboard',
                'description': 'RGB mechanical keyboard with blue switches',
                'price': 129.99,
                'user': created_users[1]
            },
            {
                'name': 'Monitor',
                'description': '27-inch 4K monitor',
                'price': 399.99,
                'user': created_users[1]
            },
            {
                'name': 'Desk Lamp',
                'description': 'LED desk lamp with adjustable brightness',
                'price': 34.99,
                'user': created_users[2]
            },
            {
                'name': 'USB Hub',
                'description': '7-port USB 3.0 hub',
                'price': 24.99,
                'user': created_users[2]
            }
        ]

        for item_data in items:
            item = Item(
                name=item_data['name'],
                description=item_data['description'],
                price=item_data['price'],
                user_id=item_data['user'].id
            )
            db.session.add(item)
            print(f"  Created item: {item_data['name']} (${item_data['price']}) - owned by {item_data['user'].username}")

        db.session.commit()

        print("\nDatabase seeded successfully!")
        print("\nSample credentials:")
        print("  Admin: admin@example.com / admin123")
        print("  User 1: john@example.com / password123")
        print("  User 2: jane@example.com / password123")


if __name__ == '__main__':
    seed_database()
