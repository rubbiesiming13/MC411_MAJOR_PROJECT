import matplotlib.pyplot as plt
import io
import base64


def generate_price_chart(days, prices):
    """
    Create simple chart and return base64 image
    """

    plt.figure()

    plt.plot(days, prices, marker='o')
    plt.title("Price Trend")
    plt.xlabel("Days Before Departure")
    plt.ylabel("Price")

    buffer = io.BytesIO()
    plt.savefig(buffer, format='png')
    buffer.seek(0)

    image_png = buffer.getvalue()
    buffer.close()

    graph = base64.b64encode(image_png)
    graph = graph.decode('utf-8')

    return graph