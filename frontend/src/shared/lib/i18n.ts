import i18n from "i18next";
import { initReactI18next } from "react-i18next";
import LanguageDetector from "i18next-browser-languagedetector";

void i18n
  .use(LanguageDetector)
  .use(initReactI18next)
  .init({
    fallbackLng: "en",
    supportedLngs: ["en", "ru"],
    interpolation: {
      escapeValue: false
    },
    resources: {
      en: {
        common: {
          appName: "Enterprise DMS",
          loading: "Loading...",
          error: "Something went wrong"
        }
      },
      ru: {
        common: {
          appName: "Корпоративная СЭД",
          loading: "Загрузка...",
          error: "Произошла ошибка"
        }
      }
    },
    ns: ["common"],
    defaultNS: "common"
  });

export { i18n };

