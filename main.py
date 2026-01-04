import stripe
import os
from flask import Flask, render_template, redirect, url_for, request
from dotenv import load_dotenv

load_dotenv()
stripe.api_key = os.getenv("STRIPE_PRIVATE_KEY")

app = Flask(__name__, template_folder=".")  # Flask application


@app.route("/", methods=["GET", "POST"])
def home():
    if request.method == "POST":
        priceId = "prod_Tiwdzs4p6fXlen"
        priceObj = stripe.Price.list(product=priceId)
        checkoutSession = stripe.checkout.Session.create(
            line_items=[
                {
                    "price": priceObj.data[0].id,
                    "quantity": 1,
                }
            ],
            mode="payment",
            success_url=url_for("success", _external=True)
            + "?session_id={CHECKOUT_SESSION_ID}",
            cancel_url=url_for("failure", _external=True)
            + "?session_id={CHECKOUT_SESSION_ID}",
        )
        return redirect(checkoutSession.url, code=303)
    return render_template("index.html")


@app.route("/success")
def success():
    sessionID = request.args.get("session_id")
    session = stripe.checkout.Session.retrieve(sessionID)
    if session.payment_status == "paid":
        return "Successfully paid:Session Id:" + sessionID
    else:
        return redirect(url_for("failure"))


@app.route("/failure")
def failure():
    return "Payment cancelled"


if __name__ == "__main__":
    app.run()
