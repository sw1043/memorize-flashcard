from flask import Flask, render_template, send_from_directory, redirect, url_for
import orjson
import os
import numpy as np

app = Flask(__name__)

with open(f"volume/index.json", "r", encoding="utf-8") as f:
    index = orjson.loads(f.read())

pages = tuple(index.keys())

def get_images(img_page):
    return index.get(img_page, {}).get('images', [])

@app.route('/')
def load_root():
    return render_template('root.html')

@app.route('/shuffle')
def load_shuffle():
    for _ in range(8):
        img_page = np.random.choice(pages)
        if get_images(img_page):
            break
    else:
        return redirect(url_for('load_notfound'))
    return redirect(url_for('load_card', img_page=img_page))

@app.route('/prevcard/<string:img_page>')
def load_prevcard(img_page):
    ppage = int(img_page) - 1
    for _ in range(len(pages)):
        if ppage < 0:
            ppage = pages[-1]
        if get_images(str(ppage)):
            break
        ppage -= 1
    else:
        return redirect(url_for('load_notfound'))
    return redirect(url_for('load_card', img_page=str(ppage)))

@app.route('/nextcard/<string:img_page>')
def load_nextcard(img_page):
    npage = int(img_page) + 1
    for _ in range(len(pages)):
        if npage >= len(pages):
            npage = pages[0]
        if get_images(str(npage)):
            break
        npage += 1
    else:
        return redirect(url_for('load_notfound'))
    return redirect(url_for('load_card', img_page=str(npage)))

@app.route('/card/<string:img_page>') 
def load_card(img_page):
    images = get_images(img_page)
    if not images:
        return redirect(url_for('load_notfound'))
    img_name = index[img_page]['name']
    return render_template('card.html', img_page=img_page, img_name=img_name, images=images)

@app.route('/images/<path:filename>')
def images(filename):
    return send_from_directory(f'volume/images', filename)

@app.route('/notfound')
def load_notfound():
    return render_template('notfound.html')

if __name__ == "__main__":
    debug = os.getenv("IS_PROD", "0") != "1"
    app.run(host="0.0.0.0", port=8000, debug=debug)
