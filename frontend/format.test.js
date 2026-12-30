// format.test.js
import { test } from "node:test";
import assert from "node:assert/strict";
import { formatNote } from "./format.js";

test("thoát ký tự HTML", () => {
  assert.equal(formatNote({ id: 1, text: "<b>hi</b>" }), "#1: &lt;b&gt;hi&lt;/b&gt;");
});
