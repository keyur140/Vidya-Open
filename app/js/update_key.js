/* Vidya Open: public key for checking signed updates (decision D28).
   Author: KEYUR SHAILESHKUMAR PATEL (ORCID https://orcid.org/0009-0008-5261-043X)
   Conducted independently; not an official Brunel University London project.
   Licence: AGPL-3.0-only (code) · Ethical Charter: ETHICAL_CHARTER.md — made for learning, never against learners.
   null = this build is not signed yet: an update is still checked file by file against its SHA-256 fingerprints.
   Once a key is set here (python -m vidya.release_sign keygen), the app refuses any update that is not signed with it. */
window.VIDYA_UPDATE_KEY = null;
