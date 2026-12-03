# Pass 6: File uploads

Only if the app takes files (profile pictures, client photos, documents). Pictures that ship with the app (illustrations, icons, a fixed set of avatars) stay in the app's `public/` folder.

1. **A bucket per kind of file**, private by default (`avatars`, `documents`), created in a migration. Public only for files anyone may see, like a profile picture on a public page.
2. **Paths start with the owner's id:** `<user id>/<file name>`. The storage policies then say: a signed-in user may read, upload, update and delete only under their own folder (`(storage.foldername(name))[1] = (select auth.uid())::text`).
3. **Limits in the bucket settings:** allowed types (`image/png, image/jpeg, image/webp` for pictures) and a maximum size (2 MB for pictures).
4. **Resize before upload** when the app already crops (a 160px avatar doesn't need a 4 MB photo). Store the file's path in the table, not a URL; make the URL when showing it (`getPublicUrl` for public buckets, `createSignedUrl` for private ones).
5. **Replacing or deleting** a picture removes the old file too.
6. **Move existing data:** pictures the app kept as data URLs in the browser are uploaded once by the sample data button or dropped; don't store data URLs in the database.

Check with the second account from pass 3: B can't open or overwrite A's files, even with the exact path.
