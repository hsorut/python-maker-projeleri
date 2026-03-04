import streamlit as st
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from sklearn.linear_model import LinearRegression
from sklearn.model_selection import train_test_split

st.set_page_config(page_title="🎟️ IMDb Puanı Tahmin Uygulaması", layout="wide")

@st.cache_data
def load_and_preprocess_data(uploaded_file):
    try:
        df = pd.read_csv(uploaded_file)
    except UnicodeDecodeError:
        uploaded_file.seek(0)
        try:
            df = pd.read_csv(uploaded_file, encoding='latin-1')
        except Exception as e:
            st.error(f"❌ Veri dosyası karakter kodlamasında hata oluştu: {e}")
            st.info("💡 İpucu: Excel'de veya Not Defteri'nde dosyanızı 'UTF-8' CSV olarak kaydedip tekrar yüklemeyi deneyin.")
            st.stop()
    except Exception as e:
        st.error(f"❌ Veri dosyası okunurken hata oluştu: {e}")
        st.warning("Lütfen geçerli bir CSV dosyası yüklediğinizden emin olun.")
        st.stop()

    try:
        # Sütun adlarını temizleme ve düzenleme
        df.columns = (
            df.columns
            .str.strip()
            .str.replace(' ', '_')
            .str.replace('\\', '', regex=False)
            .str.replace('/', '', regex=False)
        )
        return df
    except Exception as e:
        st.error(f"❌ Dosya sütun adları düzenlenirken hata oluştu: {e}")
        st.stop()

@st.cache_resource
def train_model(df):
    try:
        # Puan (hedef) sütunlarını tanımlarken sırayı önemse ve sayısallaştırılabilir olanı seç
        possible_targets = ['IMDb_Rating', 'IMDB_Rating', 'user_rating_score', 'Score', 'rating']
        
        target_col = None
        for col in possible_targets:
            if col in df.columns:
                # Kolon değerlerinin en azından %10'u sayısala çevrilebiliyorsa bu gerçek puan sütunudur. Netflix'te "rating" sütunu (PG-13) gibi değerler içeriyor.
                numeric_test = pd.to_numeric(df[col], errors='coerce')
                if numeric_test.notna().sum() > len(df) * 0.1:
                    target_col = col
                    break
        
        # Dynamically map title column
        possible_titles = ['Title', 'title', 'Name', 'Film', 'Show']
        title_col = next((col for col in possible_titles if col in df.columns), None)
        
        if not target_col:
             st.warning("⚠️ Lütfen veri setinizde en az sayılabilecek kadar *sayısal* hedef değişken (Örn: IMDb_Rating, score) bulunduğundan emin olun.")
             st.stop()
        
        # Temizleme ve hazırlık
        if 'Genre' in df.columns or 'genre' in df.columns:
            genre_name = 'Genre' if 'Genre' in df.columns else 'genre'
            df_encoded = pd.get_dummies(df, columns=[genre_name], drop_first=True)
        elif 'ratingLevel' in df.columns: # Netflix specific
            df_encoded = pd.get_dummies(df, columns=['ratingLevel'], drop_first=True)
        else:
            df_encoded = df.copy()
            st.info("ℹ️ Sınıflandırma (Kategorik) sütunu bulunamadı, model yalnızca sayısal verilerle eğitilecek.")
            
        columns_to_drop = [col_to_drop for col_to_drop in [title_col, target_col] if col_to_drop is not None]
        features = df_encoded.drop(columns=columns_to_drop, errors='ignore')
        
        # Sadece sayısal sütunlarla modeli eğitmek için (Eğer string bırakılmışsa onları kaldır)
        features = features.select_dtypes(include=[np.number])
        
        # Fill NA values since external datasets often have missing entries (e.g., Netflix Shows NA)
        features = features.fillna(features.mean(numeric_only=True))
        # Replace remaining NA with 0 if any column was entirely NA
        features = features.fillna(0)
        
        if features.empty:
            st.warning("⚠️ Modelin eğitilebileceği uygun sayısal bir özellik bulunamadı.")
            st.stop()
            
        # Hedef değişkendeki eksik verileri de temizleyelim
        target_data = df_encoded[target_col].copy()
        
        if isinstance(target_data.iloc[0], str) and '%' in target_data.iloc[0]:
             target_data = target_data.str.replace('%', '')
             
        target_data = pd.to_numeric(target_data, errors='coerce')
        valid_indices = target_data.dropna().index
        
        features = features.loc[valid_indices]
        target = target_data.loc[valid_indices]
        
        if len(features) < 10:
             st.warning("⚠️ Eğitim için yeterli (en az 10 satır) geçerli veri bulunamadı. Lütfen eksiksiz bir veri seti yükleyin.")
             st.stop()
        
        X_train, X_test, y_train, y_test = train_test_split(features, target, test_size=0.3, random_state=42)
        
        model = LinearRegression()
        model.fit(X_train, y_train)
        
        all_predictions = model.predict(features)
        
        # Sonuç DataFrame'i hazırlama
        film_names = df.loc[valid_indices, title_col] if title_col else features.index.astype(str)
        
        results_df = pd.DataFrame({
            'Film Adı': film_names,
            'Gerçek Puan': target,
            'Tahmin Edilen Puan': all_predictions.round(1)
        })
        results_df['Fark'] = (results_df['Tahmin Edilen Puan'] - results_df['Gerçek Puan']).abs().round(1)
        
        return model, features, results_df
    except Exception as e:
        st.error(f"❌ Model eğitimi sırasında beklenmeyen bir hata oluştu: {e}")
        st.warning("💡 İpucu: Veri setinizin en azından sayısal sütunlar ('Duration', 'Popularity' vb.) ve ana hedef ('IMDb_Rating') içerdiğinden emin olun.")
        st.stop()


def plot_results(results_df, chart_type, n_show):
    plot_data = results_df.head(n_show)
    
    labels = plot_data['Film Adı'].values
    y_real = plot_data['Gerçek Puan'].values
    y_pred = plot_data['Tahmin Edilen Puan'].values

    if labels.dtype == 'object':
        labels = [t if len(t) <= 15 else t[:12] + "..." for t in labels]

    fig, ax = plt.subplots(figsize=(14, 6), facecolor='none')
    ax.set_facecolor('none')

    if chart_type == "Çizgi":
        ax.plot(labels, y_real, label='🌟 Gerçek IMDb', marker='o', markersize=6, linewidth=2, color='#e50914', alpha=0.9)
        ax.plot(labels, y_pred, label='🤖 Tahmin Edilen', marker='s', markersize=6, linewidth=2, linestyle='--', color='#1f77b4', alpha=0.9)
    else:
        x_indexes = np.arange(len(labels))
        width = 0.35
        ax.bar(x_indexes - width/2, y_pred, width, label='🤖 Tahmin Edilen', color="#1f77b4", alpha=0.85, edgecolor='none', zorder=3)
        ax.bar(x_indexes + width/2, y_real, width, label='🌟 Gerçek IMDb', color="#e50914", alpha=0.85, edgecolor='none', zorder=3)
        ax.set_xticks(x_indexes)
        ax.set_xticklabels(labels)

    ax.set_title('Gerçek ve Tahmin Edilen IMDb Puanları Karşılaştırması', fontsize=16, fontweight='bold', pad=20)
    ax.set_ylabel('IMDb Puanı', fontsize=12, labelpad=10)
    
    ax.grid(True, axis='y', linestyle='--', linewidth=0.7, alpha=0.3, zorder=0)
    ax.spines['top'].set_visible(False)
    ax.spines['right'].set_visible(False)
    ax.spines['left'].set_visible(False)
    ax.spines['bottom'].set_color('#cccccc')

    ax.legend(loc='upper right', frameon=True, shadow=False, fontsize=10)
    plt.xticks(rotation=45, ha='right', fontsize=10)
    plt.yticks(fontsize=10)
    plt.tight_layout()
    return fig

def main():
    st.title("🎬 Profesyonel IMDb Puan Tahmincisi")
    st.markdown("""
    Yapay zeka modeli kullanarak filmlerin IMDb puanlarını saniyeler içinde tahmin edin. 
    Lütfen uyumlu bir CSV veri seti yükleyerek modelimizi eğitin ve yeni filmleriniz için tahminler alın.
    """)

    uploaded_file = st.file_uploader("📂 Film verisi içeren CSV dosyasını yükleyin", type=["csv"])

    if uploaded_file is not None:
        with st.spinner("Veriler yükleniyor ve ön işleme yapılıyor..."):
            df = load_and_preprocess_data(uploaded_file)
        
        with st.spinner("Model eğitiliyor..."):
            model, features, results_df = train_model(df)
            
        st.success("✅ Veri başarıyla işlendi ve yapay zeka modeli eğitildi!")
        
        st.header("📊 1. Model Performansı ve Tahminler")
        st.dataframe(results_df, use_container_width=True)

        st.subheader("📈 Veri Görselleştirme")
        
        col1, col2 = st.columns(2)
        with col1:
            n_show = st.slider("Görüntülenecek Film Sayısı:", 5, min(len(results_df), 100), 15)
        with col2:
            chart_type = st.radio("Grafik Türü Seçiniz:", ["Bar", "Çizgi"], horizontal=True)

        if n_show > 0:
            fig = plot_results(results_df, chart_type, n_show)
            st.pyplot(fig)

        # Yeni Tahmin Ekranı
        st.sidebar.header("🔮 Yeni Film Tahmini")
        
        with st.sidebar.form(key="prediction_form"):
            st.info("Eğitilen modelin bildiği özelliklere göre tahmin gerçekleştirin.")
            
            available_features = features.columns.tolist()
            genre_columns = [col for col in available_features if col.startswith("Genre_")]
            other_features = [col for col in available_features if not col.startswith("Genre_")]
            
            all_genres = [g.replace("Genre_", "") for g in genre_columns]
            
            try:
                first_genre = sorted(df['Genre'].unique())[0] if 'Genre' in df.columns else None
                if first_genre and first_genre not in all_genres:
                    all_genres.insert(0, first_genre)
            except Exception:
                pass

            selected_genre = st.selectbox("🎭 Tür (Genre)", sorted(all_genres) if all_genres else ["Bilinmiyor"])
            
            user_inputs = {}
            for feature in other_features:
                f_min = float(features[feature].min())
                f_max = float(features[feature].max())
                f_mean = float(features[feature].mean())
                
                # Streamlit slider min_value must be less than max_value
                if f_min >= f_max:
                    f_max = f_min + 1.0
                    f_mean = f_min
                
                if "duration" in feature.lower():
                    user_inputs[feature] = st.slider(f"⏱️ {feature.replace('_', ' ')} (Süre dk)", int(f_min), int(f_max), int(f_mean))
                elif "popularity" in feature.lower():
                    user_inputs[feature] = st.slider(f"🌟 {feature.replace('_', ' ')}", f_min, f_max, f_mean)
                else:
                     user_inputs[feature] = st.slider(f"{feature.replace('_', ' ')}", f_min, f_max, f_mean)

            submit_button = st.form_submit_button(label="🚀 Tahmin Et")

        if submit_button:
            input_data = pd.DataFrame(columns=available_features, index=[0]).fillna(0)
            
            genre_col_name = f"Genre_{selected_genre}"
            if genre_col_name in input_data.columns:
                input_data[genre_col_name] = 1
                
            for feature, value in user_inputs.items():
                if feature in input_data.columns:
                    input_data[feature] = value
            
            try:
                new_prediction = model.predict(input_data)
                
                st.sidebar.markdown("---")
                st.sidebar.subheader("🎯 Tahmin Sonucu")
                st.sidebar.success(f"Tahmini IMDb Puanı: **{new_prediction[0]:.1f}**")
                
                st.sidebar.caption("Girdiğiniz Özellikler:")
                summary_df = input_data.loc[:, (input_data != 0).any(axis=0)]
                st.sidebar.table(summary_df.T.rename(columns={0: 'Değer'}))
            except Exception as e:
                st.sidebar.error(f"⚠️ Tahmin sırasında hata oluştu: {e}")
                
if __name__ == "__main__":
    main()
