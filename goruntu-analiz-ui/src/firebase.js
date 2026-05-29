import { initializeApp } from "firebase/app";
import { getFirestore } from "firebase/firestore";

const firebaseConfig = {
    apiKey: "AIzaSyC_jeLOc-lZp1QgnGlc9IiGBD07yCXiNdA",
    authDomain: "goruntu-sahtecilik-analizi.firebaseapp.com",
    projectId: "goruntu-sahtecilik-analizi",
    storageBucket: "goruntu-sahtecilik-analizi.firebasestorage.app",
    messagingSenderId: "550076549426",
    appId: "1:550076549426:web:d30b5d91156b4666c5ef2b",
    measurementId: "G-X94FS5XEJZ"
};
//firebase başlatma
const app = initializeApp(firebaseConfig);
//firestore veritabanına erişim
export const db = getFirestore(app);