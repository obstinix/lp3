"use strict";

const assert = require("node:assert/strict");
const { beforeEach, test } = require("node:test");
const { contracts } = require("./index.js");

// Stands in for the ledger: the four calls the contract makes, on a Map.
function fakeContext() {
  const state = new Map();
  return {
    state,
    stub: {
      getState: async (key) => state.get(key) ?? Buffer.alloc(0),
      putState: async (key, value) => void state.set(key, value),
      getStateByRange: async (from, to) => {
        const keys = [...state.keys()].filter((key) => key >= from && key < to).sort();
        return {
          next: async () => (keys.length ? { done: false, value: { value: state.get(keys.shift()) } } : { done: true }),
          close: async () => {},
        };
      },
    },
  };
}

let contract;
let ctx;
beforeEach(() => {
  contract = new contracts[0]();
  ctx = fakeContext();
});

test("adds, reads and updates a student", async () => {
  await contract.AddStudent(ctx, "101", "Asha", "Physics");
  await contract.UpdateStudent(ctx, "101", "Asha", "Maths");
  assert.deepEqual(JSON.parse(await contract.ReadStudent(ctx, "101")), { rollNo: "101", name: "Asha", course: "Maths" });
});

test("lists only students", async () => {
  assert.equal(await contract.GetAllStudents(ctx), "[]");
  await contract.AddStudent(ctx, "2", "Ravi", "Art");
  await contract.AddStudent(ctx, "1", "Asha", "Physics");
  ctx.state.set("other", Buffer.from("{}"));
  assert.deepEqual(JSON.parse(await contract.GetAllStudents(ctx)).map((s) => s.rollNo), ["1", "2"]);
});

test("refuses duplicates, missing students and empty fields", async () => {
  await contract.AddStudent(ctx, "1", "Asha", "Physics");
  await assert.rejects(contract.AddStudent(ctx, "1", "Ravi", "Art"), /already exists/);
  await assert.rejects(contract.ReadStudent(ctx, "9"), /does not exist/);
  await assert.rejects(contract.UpdateStudent(ctx, "9", "Ravi", "Art"), /does not exist/);
  await assert.rejects(contract.AddStudent(ctx, "2", "", "Art"), /required/);
});

test("exposes only the four transactions", () => {
  const methods = Object.getOwnPropertyNames(contracts[0].prototype).filter((name) => name !== "constructor");
  assert.deepEqual(methods.sort(), ["AddStudent", "GetAllStudents", "ReadStudent", "UpdateStudent"]);
});
