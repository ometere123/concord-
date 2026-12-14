// Netlify supplies these Git integration fields automatically.
const { REPOSITORY_URL, BRANCH, CONTEXT } = process.env;
const expected = /^(?:https:\/\/github\.com\/|git@github\.com:|ssh:\/\/git@github\.com\/)ometere123\/concord-(?:\.git)?$/;
if (!expected.test(REPOSITORY_URL) || BRANCH !== "main" || CONTEXT !== "production") {
  throw Error("Deploy only from ometere123/concord- on main through production Git integration");
}
