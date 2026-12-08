"""Exercise the Web, PublicApi and SQL-backed catalog as one running system."""

import html
import json
import re
import sys
import time
import unittest
from http.cookiejar import CookieJar
from urllib.error import HTTPError
from urllib.parse import urlencode, urljoin
from urllib.request import build_opener, HTTPCookieProcessor

WEB = "http://127.0.0.1:19301"
API = "http://127.0.0.1:19302/api"


class CatalogJourney(unittest.TestCase):
    def setUp(self):
        self.client = build_opener(HTTPCookieProcessor(CookieJar()))

    def catalog(self, **params):
        with self.client.open(f"{API}/catalog-items?{urlencode(params)}", timeout=15) as result:
            return json.load(result)["catalogItems"]

    def page(self, route):
        with self.client.open(WEB + route, timeout=15) as result:
            return result.read().decode()

    def test_product_matches_web_and_api(self):
        web = html.unescape(self.page("/"))
        first = self.catalog(pageIndex=0, pageSize=1)[0]
        self.assertIn(first["name"], web)
        with self.client.open(f"{API}/catalog-items/{first['id']}", timeout=15) as result:
            single = json.load(result)["catalogItem"]
        for key in ("id", "name", "price", "catalogBrandId"):
            self.assertEqual(first[key], single[key], key)

    def test_pages_contain_distinct_products(self):
        first = self.catalog(pageSize=2, pageIndex=0)
        second = self.catalog(pageSize=2, pageIndex=1)
        self.assertEqual((len(first), len(second)), (2, 2))
        self.assertTrue({row["id"] for row in first}.isdisjoint(row["id"] for row in second))

    def test_brand_and_type_apply_together(self):
        item = self.catalog(pageSize=1)[0]
        brand, kind = item["catalogBrandId"], item["catalogTypeId"]
        rows = self.catalog(catalogBrandId=brand, catalogTypeId=kind, pageSize=100)
        self.assertIn(item["id"], [row["id"] for row in rows])
        self.assertTrue(all((row["catalogBrandId"], row["catalogTypeId"]) == (brand, kind) for row in rows))

    def test_unknown_catalog_item(self):
        with self.assertRaises(HTTPError) as error:
            self.client.open(f"{API}/catalog-items/2147483647", timeout=15)
        self.assertEqual(error.exception.code, 404)

    def test_add_product_to_anonymous_basket(self):
        self.assertIn("Basket is empty", self.page("/Basket"))
        web = self.page("/")
        forms = re.findall(r'<form\b[^>]*action="([^"]*)"[^>]*>(.*?)</form>', web, re.S)
        action, form = next((route, body) for route, body in forms if 'name="price"' in body)
        fields = {}
        for tag in re.findall(r'<input\b[^>]*>', form):
            attributes = dict(re.findall(r'(\w+)="([^"]*)"', tag))
            if "name" in attributes:
                fields[attributes["name"]] = html.unescape(attributes.get("value", ""))
        self.assertIn("__RequestVerificationToken", fields)
        with self.client.open(urljoin(WEB, html.unescape(action)), urlencode(fields).encode(), timeout=15) as result:
            self.assertEqual(result.status, 200)
        basket = html.unescape(self.page("/Basket"))
        self.assertIn(fields["name"], basket)
        self.assertNotIn("Basket is empty", basket)


if __name__ == "__main__":
    unittest.main(verbosity=2)

