// // 使用 fetch 发送请求到 Nasdaq Data Link API
// fetch("https://data.nasdaq.com/api/v3/datatables/AS/SP500/metadata?api_key=zJV59WjsxLEXGdoqk1_B")
//   .then(response => {
//     if (!response.ok) {
//       throw new Error('网络响应不正常');
//     }
//     return response.json();
//   })
//   .then(data => {
//     console.log('获取到的数据:', data);
//     // 在这里处理返回的数据
//   })
//   .catch(error => {
//     console.error('获取数据时出错:', error);
//   });
