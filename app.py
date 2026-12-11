from flask import Flask, render_template, request, redirect
from lib import *
app = Flask(__name__)
usuario_logado = -1
if __name__ == "__main__":
    app.run(debug=True)
