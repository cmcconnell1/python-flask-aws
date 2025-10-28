"""
Application entry point.
"""

import os
from dotenv import load_dotenv

from app import create_app

# Load environment variables
load_dotenv()

# Create application instance
app = create_app(os.getenv("FLASK_ENV", "development"))


if __name__ == "__main__":
    app.run(
        host=os.getenv("HOST", "0.0.0.0"),
        port=int(os.getenv("PORT", "5000")),
        debug=app.config.get("DEBUG", False)
    )
