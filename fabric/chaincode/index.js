"use strict";

const { Contract } = require("fabric-contract-api");

const key = (rollNo) => `student_${rollNo}`;

// These stay outside the class, because Fabric exposes every method of a contract as a transaction.
async function find(ctx, rollNo) {
  const data = await ctx.stub.getState(key(rollNo));
  return data?.length ? Buffer.from(data).toString("utf8") : null;
}

async function save(ctx, rollNo, name, course) {
  if (!rollNo || !name || !course) throw new Error("rollNo, name and course are required");
  const student = JSON.stringify({ rollNo, name, course });
  await ctx.stub.putState(key(rollNo), Buffer.from(student));
  return student;
}

class StudentRegistry extends Contract {
  async AddStudent(ctx, rollNo, name, course) {
    if (await find(ctx, rollNo)) throw new Error(`Student ${rollNo} already exists`);
    return save(ctx, rollNo, name, course);
  }

  async UpdateStudent(ctx, rollNo, name, course) {
    await this.ReadStudent(ctx, rollNo);
    return save(ctx, rollNo, name, course);
  }

  async ReadStudent(ctx, rollNo) {
    const student = await find(ctx, rollNo);
    if (!student) throw new Error(`Student ${rollNo} does not exist`);
    return student;
  }

  async GetAllStudents(ctx) {
    const students = [];
    const iterator = await ctx.stub.getStateByRange("student_", "student_\uffff");
    try {
      for (let item = await iterator.next(); !item.done; item = await iterator.next()) {
        students.push(JSON.parse(Buffer.from(item.value.value).toString("utf8")));
      }
    } finally {
      await iterator.close();
    }
    return JSON.stringify(students);
  }
}

module.exports.contracts = [StudentRegistry];
