import { Button } from "@/components/ui/button";

const Landing = () => {
  return (
    <div className="min-h-screen bg-white">
      {/* Section 1: Hero */}
      <section className="relative bg-gradient-to-b from-gray-50 to-white overflow-hidden">
        <div className="max-w-[1200px] mx-auto px-8 py-20">
          <div className="grid grid-cols-1 lg:grid-cols-2 gap-12 items-center">
            {/* Left Content */}
            <div className="space-y-8">
              <div className="space-y-6">
                <h1 className="text-5xl lg:text-6xl font-bold leading-tight text-gray-900">
                  社長、あなたは優秀で<br />す。<br />
                  会社が伸びないのは、
                </h1>
                <p className="text-4xl lg:text-5xl font-bold leading-tight text-gray-900">
                  管理職が「目標達成<br />のやり方」を<br />
                  知らないだけです。
                </p>
              </div>

              <div className="h-1 w-32 bg-red-600"></div>

              <div className="space-y-4 text-gray-600">
                <p className="text-lg">
                  私は、トップセールスに頼らず、<br />
                  チームで全国No.1を取り続けた<br />
                  目標達成の仕組みを管理職育成に落とし込んできました。
                </p>
                <p className="text-lg font-medium">
                  社長は、もっと楽をしていい。
                </p>
              </div>
            </div>

            {/* Right Image */}
            <div className="relative">
              <div className="relative z-10">
                <img
                  src="/api/placeholder/600/700"
                  alt="代表者"
                  className="w-full h-auto object-cover rounded-lg shadow-2xl"
                />
              </div>
              {/* Decorative arrows - matching Figma design */}
              <div className="absolute -left-12 top-1/4 text-red-600 text-6xl font-bold opacity-70">
                ←
              </div>
              <div className="absolute -right-12 top-1/3 text-red-600 text-6xl font-bold opacity-70">
                →
              </div>
              <div className="absolute right-1/4 -bottom-8 text-red-600 text-6xl font-bold opacity-70">
                ↓
              </div>
            </div>
          </div>
        </div>
      </section>

      {/* CTA Section */}
      <section className="py-16 bg-white">
        <div className="max-w-[1200px] mx-auto px-8">
          <div className="flex justify-center">
            <button className="group relative bg-gradient-to-r from-orange-400 to-orange-500 hover:from-orange-500 hover:to-orange-600 text-white px-16 py-8 rounded-full text-2xl font-bold shadow-2xl transition-all duration-300 hover:scale-105 flex items-center gap-6">
              <span className="bg-white text-orange-500 rounded-full w-20 h-20 flex items-center justify-center text-3xl font-bold">
                今すぐ
              </span>
              <span>
                管理職の目標達成力を<br />
                高める無料セミナーへ
              </span>
              <div className="absolute -right-8 top-1/2 -translate-y-1/2 w-16 h-16 border-4 border-red-600 rounded-full"></div>
            </button>
          </div>
        </div>
      </section>

      {/* Section 2: Team Goal Achievement Mechanism */}
      <section className="py-20 bg-gray-50">
        <div className="max-w-[1200px] mx-auto px-8">
          <div className="grid grid-cols-1 lg:grid-cols-2 gap-16 items-center">
            {/* Left Content */}
            <div className="space-y-8">
              <div className="bg-white p-8 rounded-lg shadow-lg">
                <h2 className="text-2xl font-bold text-red-600 mb-6">
                  個人向け目標達成メカニズムを、管理職・チーム用に最適化した<br />
                  《チーム目標達成メカニズム》
                </h2>
              </div>

              <div className="space-y-6">
                <h3 className="text-3xl font-bold text-gray-900">これは、</h3>

                <ul className="space-y-4 text-lg text-gray-700">
                  <li className="flex items-start gap-3">
                    <span className="text-red-600 font-bold">•</span>
                    <span>チーム目標を構造的に理解し</span>
                  </li>
                  <li className="flex items-start gap-3">
                    <span className="text-red-600 font-bold">•</span>
                    <span>達成までのフェーズを設計し</span>
                  </li>
                  <li className="flex items-start gap-3">
                    <span className="text-red-600 font-bold">•</span>
                    <span>必要な行動・スキルを明確にし</span>
                  </li>
                  <li className="flex items-start gap-3">
                    <span className="text-red-600 font-bold">•</span>
                    <span>障害を事前に潰し</span>
                  </li>
                  <li className="flex items-start gap-3">
                    <span className="text-red-600 font-bold">•</span>
                    <span>修正しながら必ず前進させる</span>
                  </li>
                </ul>

                <p className="text-2xl font-bold text-gray-900 pt-4">
                  ための再現性ある仕組みです。
                </p>
              </div>

              <div className="bg-yellow-200 p-6 rounded-lg">
                <p className="text-lg text-gray-900 leading-relaxed">
                  <span className="font-bold">私はこれを使って、管理職が「毎回、目標を達成できる力」を</span><br />
                  <span className="font-bold">習得できるよう支援してきました。</span>
                </p>
              </div>
            </div>

            {/* Right Image */}
            <div className="relative">
              <img
                src="/api/placeholder/600/700"
                alt="代表者説明"
                className="w-full h-auto object-cover rounded-lg shadow-xl"
              />
              <div className="absolute -left-16 top-1/3 text-red-600 text-6xl font-bold opacity-70">
                ←
              </div>
              <div className="absolute -right-8 top-1/2 text-red-600 text-6xl font-bold opacity-70">
                →
              </div>
            </div>
          </div>
        </div>
      </section>

      {/* Section 3: Reason for Success */}
      <section className="py-20 bg-white">
        <div className="max-w-[1200px] mx-auto px-8">
          <div className="relative">
            {/* Background Image with Overlay */}
            <div className="relative h-[500px] rounded-2xl overflow-hidden">
              <img
                src="/api/placeholder/1200/500"
                alt="会議の様子"
                className="w-full h-full object-cover"
              />
              <div className="absolute inset-0 bg-gradient-to-r from-black/70 to-black/40"></div>

              {/* Content Overlay */}
              <div className="absolute inset-0 flex items-center">
                <div className="max-w-[800px] px-12 text-white space-y-8">
                  <div className="flex items-center gap-6">
                    <div className="bg-white text-red-600 rounded-full px-8 py-4 font-bold text-xl">
                      実績・信頼
                    </div>
                    <h2 className="text-4xl font-bold">
                      このメカニズムが<br />
                      現場で機能してきた理由...
                    </h2>
                  </div>
                </div>
              </div>

              {/* Decorative Circle */}
              <div className="absolute left-12 top-12 w-48 h-48 border-4 border-red-600 rounded-full opacity-70"></div>
            </div>
          </div>
        </div>
      </section>

      {/* Section 4: Problems Section */}
      <section className="py-20 bg-gray-900 text-white">
        <div className="max-w-[1200px] mx-auto px-8">
          <div className="space-y-12">
            <div className="text-center space-y-6">
              <h2 className="text-4xl lg:text-5xl font-bold">
                こんなお悩みはありませんか？
              </h2>
            </div>

            <div className="grid grid-cols-1 md:grid-cols-2 gap-8">
              {[
                "毎回、同じ「優秀な社員」に頼っている",
                "管理職を信じて待っても、期待外れで終わる",
                "事業拡大が必要なのに、実現できる人材がいない",
                "売上・利益が、昨年を超えない。停滞している",
                "管理職に「考えろ」と言っても、思い付きしか出てこない"
              ].map((problem, index) => (
                <div
                  key={index}
                  className="bg-white/10 backdrop-blur-sm border border-white/20 rounded-lg p-6 hover:bg-white/15 transition-all"
                >
                  <p className="text-xl leading-relaxed">{problem}</p>
                </div>
              ))}
            </div>

            <div className="text-center pt-8">
              <p className="text-3xl font-bold text-yellow-400">
                思い当たる、あなたへお伝えしたい
              </p>
            </div>
          </div>
        </div>
      </section>

      {/* Section 5: Solution Message */}
      <section className="py-20 bg-white">
        <div className="max-w-[1200px] mx-auto px-8">
          <div className="space-y-12 text-center">
            <h2 className="text-4xl lg:text-5xl font-bold text-gray-900 leading-tight">
              管理職の目標達成力が上がると、<br />
              会社の売り上げは、ここで変わります。
            </h2>

            <div className="bg-gray-50 rounded-2xl p-12 space-y-8">
              <p className="text-2xl text-gray-700 leading-relaxed">
                あなたは社長として、新しい事業や商品を生み出してきました。<br />
                優れた戦略や、企画力、洞察力も持っているでしょう。<br />
                <br />
                しかし、それらを実現できる<span className="font-bold text-red-600">「管理職の力」</span>が追いついていません。
              </p>

              <div className="bg-red-50 border-l-4 border-red-600 p-8">
                <p className="text-xl text-gray-900">
                  <span className="font-bold">管理職が目標達成のやり方を学ぶと、</span><br />
                  <span className="font-bold text-red-600 text-2xl">チーム全体が動き出し、会社が伸びる。ここで変わります。</span>
                </p>
              </div>
            </div>
          </div>
        </div>
      </section>

      {/* Section 6: Seminar Introduction */}
      <section className="py-20 bg-gray-50">
        <div className="max-w-[1200px] mx-auto px-8">
          <div className="grid grid-cols-1 lg:grid-cols-2 gap-12 items-center">
            {/* Left Content */}
            <div className="space-y-8">
              <div className="space-y-6">
                <h2 className="text-4xl font-bold text-gray-900">
                  1時間、<br />
                  実演を受けてみてください
                </h2>

                <div className="bg-white rounded-lg shadow-lg p-8 space-y-6">
                  <div className="flex items-start gap-4">
                    <div className="bg-yellow-400 rounded-full w-12 h-12 flex items-center justify-center flex-shrink-0 font-bold">
                      1
                    </div>
                    <div>
                      <h3 className="text-xl font-bold mb-2">基本の考え方を学ぶ</h3>
                      <p className="text-gray-600">目標とは何か、なぜ達成できないのか</p>
                    </div>
                  </div>

                  <div className="flex items-start gap-4">
                    <div className="bg-yellow-400 rounded-full w-12 h-12 flex items-center justify-center flex-shrink-0 font-bold">
                      2
                    </div>
                    <div>
                      <h3 className="text-xl font-bold mb-2">構造を理解する</h3>
                      <p className="text-gray-600">チーム目標達成の「型」を知る</p>
                    </div>
                  </div>

                  <div className="flex items-start gap-4">
                    <div className="bg-yellow-400 rounded-full w-12 h-12 flex items-center justify-center flex-shrink-0 font-bold">
                      3
                    </div>
                    <div>
                      <h3 className="text-xl font-bold mb-2">実際の事例で体感</h3>
                      <p className="text-gray-600">現場で使える状態にする</p>
                    </div>
                  </div>
                </div>
              </div>

              <div className="bg-yellow-100 border-l-4 border-yellow-600 p-6">
                <p className="text-lg font-medium text-gray-900">
                  このセミナーを受けることで、明日から使える<br />
                  具体的な手法を手に入れることができます。
                </p>
              </div>
            </div>

            {/* Right - CTA Card */}
            <div className="bg-gradient-to-br from-orange-400 to-orange-600 rounded-2xl p-12 text-white space-y-8 shadow-2xl">
              <div className="text-center space-y-4">
                <p className="text-2xl font-bold">無料オンラインセミナー</p>
                <h3 className="text-4xl font-bold leading-tight">
                  管理職の<br />
                  目標達成力を高める<br />
                  実践メソッド
                </h3>
              </div>

              <div className="bg-white/20 backdrop-blur-sm rounded-lg p-6 space-y-3">
                <div className="flex items-center gap-3">
                  <span className="text-3xl">📅</span>
                  <span className="text-lg">開催日時：ご希望の日程で調整</span>
                </div>
                <div className="flex items-center gap-3">
                  <span className="text-3xl">⏰</span>
                  <span className="text-lg">所要時間：約60分</span>
                </div>
                <div className="flex items-center gap-3">
                  <span className="text-3xl">💻</span>
                  <span className="text-lg">形式：オンライン（Zoom）</span>
                </div>
                <div className="flex items-center gap-3">
                  <span className="text-3xl">💰</span>
                  <span className="text-lg font-bold">参加費：完全無料</span>
                </div>
              </div>

              <button className="w-full bg-white text-orange-600 py-6 rounded-full text-2xl font-bold hover:bg-gray-100 transition-all duration-300 hover:scale-105 shadow-xl">
                今すぐ申し込む →
              </button>
            </div>
          </div>
        </div>
      </section>

      {/* Final CTA */}
      <section className="py-16 bg-gray-900 text-white">
        <div className="max-w-[1200px] mx-auto px-8">
          <div className="text-center space-y-8">
            <h2 className="text-4xl font-bold">
              社長が今ここで決断すれば、<br />
              会社は変わり始めます。
            </h2>

            <div className="flex justify-center">
              <button className="bg-gradient-to-r from-orange-400 to-orange-500 hover:from-orange-500 hover:to-orange-600 text-white px-16 py-8 rounded-full text-2xl font-bold shadow-2xl transition-all duration-300 hover:scale-105">
                無料セミナーに参加する
              </button>
            </div>

            <p className="text-gray-400 text-lg">
              ※ 参加後の無理な営業は一切ありません
            </p>
          </div>
        </div>
      </section>
    </div>
  );
};

export default Landing;
