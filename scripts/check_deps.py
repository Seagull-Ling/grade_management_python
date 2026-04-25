import sys
print("Python version:", sys.version)

try:
    import flask
    print("Flask:", flask.__version__)
except ImportError as e:
    print("Flask NOT FOUND:", e)

try:
    import flask_login
    print("Flask-Login: OK")
except ImportError as e:
    print("Flask-Login NOT FOUND:", e)

try:
    import flask_wtf
    print("Flask-WTF: OK")
except ImportError as e:
    print("Flask-WTF NOT FOUND:", e)

try:
    import openpyxl
    print("openpyxl:", openpyxl.__version__)
except ImportError as e:
    print("openpyxl NOT FOUND:", e)

try:
    import werkzeug
    print("Werkzeug:", werkzeug.__version__)
except ImportError as e:
    print("Werkzeug NOT FOUND:", e)

print("\n=== All checks complete ===")
