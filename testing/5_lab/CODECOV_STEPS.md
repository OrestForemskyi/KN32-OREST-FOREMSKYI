# Коротка інструкція: Codecov

Цей файл — лише інструкція для додаткового пункту; після виконання його можна видалити.

1. Відкрийте [codecov.io](https://app.codecov.io/) та увійдіть через GitHub.
2. Додайте до Codecov репозиторій `OrestForemskyi/KN32-OREST-FOREMSKYI`.
3. Якщо Codecov просить токен, скопіюйте його та додайте в GitHub: **Settings → Secrets and variables → Actions → New repository secret**. Назва секрету — `CODECOV_TOKEN`.
4. У `.github/workflows/lab5-coverage.yml` після кроку `Run pytest with branch coverage` додайте:

   ```yaml
   - name: Upload coverage to Codecov
     uses: codecov/codecov-action@v5
     with:
       files: testing/5_lab/coverage.xml
       token: ${{ secrets.CODECOV_TOKEN }}
   ```

5. Збережіть зміни та надішліть їх у GitHub. Перейдіть у **Actions**, відкрийте запуск **Lab 5 Coverage** та дочекайтеся успішного виконання кроку Codecov.
6. У Codecov відкрийте репозиторій, перейдіть до **Settings → Badges**, скопіюйте Markdown-бейдж і додайте його на початок README, якщо це потрібно для здачі.
